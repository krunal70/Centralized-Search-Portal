from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .models import TransportStatus

class TransportBase(BaseModel):
    carrier_id: int
    purchase_id: int
    pickup_location: str
    delivery_location: str
    schedule_date: datetime
    status: TransportStatus = TransportStatus.SCHEDULED

class TransportCreate(TransportBase):
    pass

class TransportUpdate(BaseModel):
    status: Optional[TransportStatus] = None
    schedule_date: Optional[datetime] = None

class TransportResponse(TransportBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
