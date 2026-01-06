from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.sql import func
import enum
from .database import Base

class TransportStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class Transport(Base):
    __tablename__ = "transports"

    id = Column(Integer, primary_key=True, index=True)
    carrier_id = Column(Integer, index=True)
    purchase_id = Column(Integer, index=True)
    pickup_location = Column(String)
    delivery_location = Column(String)
    schedule_date = Column(DateTime)
    status = Column(String, default=TransportStatus.SCHEDULED.value)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
