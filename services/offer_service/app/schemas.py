from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .models import OfferStatus

class OfferBase(BaseModel):
    seller_id: int
    vin: str
    make: str
    model: str
    year: int
    price: float
    currency: str = "USD"
    location: str
    condition: str
    status: OfferStatus = OfferStatus.ACTIVE

class OfferCreate(OfferBase):
    pass

class OfferUpdate(BaseModel):
    price: Optional[float] = None
    location: Optional[str] = None
    condition: Optional[str] = None
    status: Optional[OfferStatus] = None

class OfferResponse(OfferBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
