from sqlalchemy.orm import Session

from app.core.models import Product, Customer, PurchaseHistory
from app.integrations.twilio_client import twilio_client
from app.modules.reengagement.models import ReengagementEvent
from app.modules.reengagement.messaging import render_message


def find_matched_customers(db: Session, product_id: int) -> list[Customer]:
    """Find past buyers of this product — candidates for a restock re-engagement message."""
    rows = (
        db.query(Customer)
        .join(PurchaseHistory, PurchaseHistory.customer_id == Customer.id)
        .filter(PurchaseHistory.product_id == product_id)
        .distinct()
        .all()
    )
    return rows


def trigger_reengagement(db: Session, product_id: int, triggered_by: str = "restock") -> list[dict]:
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return []

    customers = find_matched_customers(db, product_id)
    results = []

    for customer in customers:
        message = render_message(customer.name, product.name)
        send_result = twilio_client.send_message(customer.phone_number, message)

        event = ReengagementEvent(
            product_id=product.id,
            customer_id=customer.id,
            triggered_by=triggered_by,
            status=send_result["status"],
        )
        db.add(event)
        results.append(
            {
                "customer_id": customer.id,
                "customer_name": customer.name,
                "phone_number": customer.phone_number,
                "status": send_result["status"],
                "message": message,
            }
        )

    db.commit()
    return results
