from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.modules.reengagement.models import ReengagementEvent
from app.modules.reengagement import service

router = APIRouter(prefix="/reengagement", tags=["reengagement"])


@router.get("/events")
def list_events(db: Session = Depends(get_db), _user=Depends(get_current_user)):
    events = db.query(ReengagementEvent).order_by(ReengagementEvent.message_sent_at.desc()).all()
    return [
        {
            "id": e.id,
            "product_id": e.product_id,
            "customer_id": e.customer_id,
            "triggered_by": e.triggered_by,
            "message_sent_at": e.message_sent_at,
            "status": e.status,
        }
        for e in events
    ]


@router.get("/customers/{product_id}")
def preview_customers(product_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Preview which customers would be messaged, before actually sending."""
    customers = service.find_matched_customers(db, product_id)
    return [{"id": c.id, "name": c.name, "phone_number": c.phone_number} for c in customers]


@router.post("/trigger/{product_id}")
def trigger(product_id: int, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    """Manually trigger a restock re-engagement send for demo purposes."""
    results = service.trigger_reengagement(db, product_id)
    return {"messages_sent": len(results), "details": results}
