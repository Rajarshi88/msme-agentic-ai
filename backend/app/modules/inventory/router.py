from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.core.models import Product
from app.modules.inventory.models import DemandForecast, Alert
from app.modules.inventory import service

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("/products")
def list_products(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    products = db.query(Product).all()
    return [
        {
            "id": p.id,
            "sku": p.sku,
            "name": p.name,
            "current_stock": p.current_stock,
            "reorder_threshold": p.reorder_threshold,
        }
        for p in products
    ]


@router.get("/forecasts/{product_id}")
def get_forecasts(product_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    forecasts = (
        db.query(DemandForecast)
        .filter(DemandForecast.product_id == product_id)
        .order_by(DemandForecast.generated_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": f.id,
            "predicted_depletion_date": f.predicted_depletion_date,
            "confidence": f.confidence,
            "generated_at": f.generated_at,
        }
        for f in forecasts
    ]


@router.get("/alerts")
def list_alerts(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    alerts = db.query(Alert).order_by(Alert.created_at.desc()).all()
    return [
        {
            "id": a.id,
            "product_id": a.product_id,
            "type": a.type,
            "message": a.message,
            "created_at": a.created_at,
            "acknowledged": a.acknowledged,
        }
        for a in alerts
    ]


@router.post("/alerts/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        return {"error": "not found"}
    alert.acknowledged = True
    db.commit()
    return {"success": True}


@router.post("/run-forecast")
def trigger_forecast(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Manual trigger for demo purposes — normally run by the scheduler."""
    service.sync_shopify_data(db)
    results = service.run_forecast_for_all_products(db)
    return {"forecasts_generated": len(results)}
