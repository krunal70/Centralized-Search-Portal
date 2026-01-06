from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from . import models, schemas, database, events

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Transport Service")

@app.post("/transports/", response_model=schemas.TransportResponse)
def create_transport(transport: schemas.TransportCreate, db: Session = Depends(database.get_db)):
    db_transport = models.Transport(**transport.model_dump())
    db.add(db_transport)
    db.commit()
    db.refresh(db_transport)
    
    events.publish_event("transport.created", {
        "id": db_transport.id,
        "carrier_id": db_transport.carrier_id,
        "purchase_id": db_transport.purchase_id,
        "pickup_location": db_transport.pickup_location,
        "delivery_location": db_transport.delivery_location,
        "schedule_date": db_transport.schedule_date.isoformat() if db_transport.schedule_date else None,
        "status": db_transport.status,
        "created_at": db_transport.created_at.isoformat() if db_transport.created_at else None
    })
    
    return db_transport

@app.get("/transports/{transport_id}", response_model=schemas.TransportResponse)
def read_transport(transport_id: int, db: Session = Depends(database.get_db)):
    transport = db.query(models.Transport).filter(models.Transport.id == transport_id).first()
    if transport is None:
        raise HTTPException(status_code=404, detail="Transport not found")
    return transport

@app.get("/transports/", response_model=List[schemas.TransportResponse])
def list_transports(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    transports = db.query(models.Transport).offset(skip).limit(limit).all()
    return transports
