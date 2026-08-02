from datetime import datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.models import Product, SalesTransaction
from app.integrations.shopify_client import shopify_client
from app.modules.inventory.models import DemandForecast, Alert
from app.modules.inventory.forecasting import forecast_depletion_date

REORDER_LEAD_TIME_DAYS = 7
DUPLICATE_ALERT_WINDOW_DAYS = 3


def sync_shopify_data(db: Session):
    """Pull recent orders + inventory from Shopify. No-op (uses seeded data) in demo mode."""
    if not shopify_client.is_configured:
        return {"synced": False, "reason": "demo_mode_or_not_configured"}

    orders = shopify_client.fetch_recent_orders()
    products = shopify_client.fetch_inventory_levels()

    for p in products:
        product = db.query(Product).filter(Product.shopify_product_id == str(p["id"])).first()
        if product:
            variant = p.get("variants", [{}])[0]
            product.current_stock = variant.get("inventory_quantity", product.current_stock)

    db.commit()
    return {"synced": True, "orders_fetched": len(orders), "products_synced": len(products)}


def run_forecast_for_all_products(db: Session):
    """Generate a demand forecast for every product with enough sales history."""
    products = db.query(Product).all()
    results = []

    for product in products:
        daily_sales = _get_daily_sales_series(db, product.id, days=30)
        if len(daily_sales) < 5:
            continue

        predicted_date, confidence = forecast_depletion_date(daily_sales, product.current_stock)
        if predicted_date is None:
            continue

        forecast = DemandForecast(
            product_id=product.id,
            predicted_depletion_date=predicted_date,
            confidence=confidence,
        )
        db.add(forecast)
        results.append(forecast)

        _maybe_create_reorder_alert(db, product, predicted_date)

    db.commit()
    return results


def _get_daily_sales_series(db: Session, product_id: int, days: int = 30) -> list[float]:
    since = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(func.date(SalesTransaction.sale_date), func.sum(SalesTransaction.quantity))
        .filter(SalesTransaction.product_id == product_id, SalesTransaction.sale_date >= since)
        .group_by(func.date(SalesTransaction.sale_date))
        .order_by(func.date(SalesTransaction.sale_date))
        .all()
    )
    return [float(qty) for _, qty in rows]


def _maybe_create_reorder_alert(db: Session, product: Product, predicted_depletion_date: datetime):
    alert_trigger_date = predicted_depletion_date - timedelta(days=REORDER_LEAD_TIME_DAYS)
    if alert_trigger_date > datetime.utcnow():
        return  # not time to alert yet

    recent_cutoff = datetime.utcnow() - timedelta(days=DUPLICATE_ALERT_WINDOW_DAYS)
    existing = (
        db.query(Alert)
        .filter(Alert.product_id == product.id, Alert.type == "reorder", Alert.created_at >= recent_cutoff)
        .first()
    )
    if existing:
        return  # avoid duplicate alerts

    days_left = max(0, (predicted_depletion_date - datetime.utcnow()).days)
    alert = Alert(
        product_id=product.id,
        type="reorder",
        message=f"'{product.name}' (SKU {product.sku}) is predicted to run out in ~{days_left} day(s). Reorder soon.",
    )
    db.add(alert)
