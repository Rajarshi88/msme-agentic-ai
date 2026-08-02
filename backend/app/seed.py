"""
Seeds demo data so the dashboard is fully demoable without live Shopify /
Twilio credentials. Run with: python -m app.seed
"""
from datetime import datetime, timedelta
import random

from app.database import SessionLocal, engine, Base
from app.core.models import Product, Customer, SalesTransaction, PurchaseHistory
from app.auth import hash_password
from app.config import settings

# import module models so create_all sees them
from app.modules.inventory.models import DemandForecast, Alert  # noqa
from app.modules.reengagement.models import ReengagementEvent  # noqa


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if db.query(Product).first():
        print("Data already seeded, skipping.")
        return

    products = [
        Product(sku="TILE-001", name="Ceramic Floor Tile (Box of 10)", current_stock=4, reorder_threshold=10),
        Product(sku="PAINT-002", name="Weatherproof Exterior Paint 20L", current_stock=2, reorder_threshold=5),
        Product(sku="FAUCET-003", name="Chrome Kitchen Faucet", current_stock=15, reorder_threshold=8),
        Product(sku="WOOD-004", name="Engineered Oak Flooring (sqm)", current_stock=0, reorder_threshold=20),
    ]
    db.add_all(products)
    db.commit()

    customers = [
        Customer(name="Ramesh Gowda", phone_number="+919900011122", email="ramesh@example.com"),
        Customer(name="Priya Nair", phone_number="+919900033344", email="priya@example.com"),
        Customer(name="Ankit Sharma", phone_number="+919900055566", email="ankit@example.com"),
    ]
    db.add_all(customers)
    db.commit()

    # Sales history: last 30 days, so forecasting has data to work with
    for product in products:
        base_velocity = random.uniform(0.5, 3.0)
        for day_offset in range(30, 0, -1):
            if random.random() < 0.6:  # not every day has a sale
                qty = max(1, int(random.gauss(base_velocity, 0.5)))
                db.add(
                    SalesTransaction(
                        product_id=product.id,
                        quantity=qty,
                        sale_date=datetime.utcnow() - timedelta(days=day_offset),
                        source="shopify",
                    )
                )

    # Purchase history so re-engagement has customers to match against
    db.add_all(
        [
            PurchaseHistory(customer_id=customers[0].id, product_id=products[0].id),
            PurchaseHistory(customer_id=customers[1].id, product_id=products[0].id),
            PurchaseHistory(customer_id=customers[1].id, product_id=products[3].id),
            PurchaseHistory(customer_id=customers[2].id, product_id=products[3].id),
        ]
    )

    db.commit()
    print(f"Seeded {len(products)} products, {len(customers)} customers, sales + purchase history.")
    print(f"Login with: {settings.owner_email} / {settings.owner_password}")
    db.close()


if __name__ == "__main__":
    seed()
