from sqlalchemy import Column, Integer, String, Float, DateTime, Enum
from sqlalchemy.sql import func
import enum
from .database import Base

class OfferStatus(str, enum.Enum):
    ACTIVE = "active"
    SOLD = "sold"
    CANCELLED = "cancelled"

class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, index=True)
    vin = Column(String, index=True)
    make = Column(String)
    model = Column(String)
    year = Column(Integer)
    price = Column(Float)
    currency = Column(String, default="USD")
    location = Column(String)
    condition = Column(String)
    status = Column(String, default=OfferStatus.ACTIVE.value)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
