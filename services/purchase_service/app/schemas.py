from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .models import PurchaseStatus

class PurchaseBase(BaseModel):
    buyer_id: int
    offer_id: int
    amount: float
    currency: str = "USD"
    status: PurchaseStatus = PurchaseStatus.PENDING
    buyer_details: str

class PurchaseCreate(PurchaseBase):
    pass

class PurchaseUpdate(BaseModel):
    status: Optional[PurchaseStatus] = None
    buyer_details: Optional[str] = None

class PurchaseResponse(PurchaseBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
