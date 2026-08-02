from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey

from app.database import Base


class ReengagementEvent(Base):
    __tablename__ = "reengagement_events"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    triggered_by = Column(String, default="restock")
    message_sent_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="pending")  # demo_sent | sent | failed
