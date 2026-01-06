from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from . import models, schemas, database, events

# Create tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Offer Service")

@app.post("/offers/", response_model=schemas.OfferResponse)
def create_offer(offer: schemas.OfferCreate, db: Session = Depends(database.get_db)):
    db_offer = models.Offer(**offer.model_dump())
    db.add(db_offer)
    db.commit()
    db.refresh(db_offer)
    
    # Publish event
    events.publish_event("offer.created", {
        "id": db_offer.id,
        "seller_id": db_offer.seller_id,
        "vin": db_offer.vin,
        "make": db_offer.make,
        "model": db_offer.model,
        "year": db_offer.year,
        "price": db_offer.price,
        "location": db_offer.location,
        "condition": db_offer.condition,
        "status": db_offer.status,
        "created_at": db_offer.created_at.isoformat() if db_offer.created_at else None
    })
    
    return db_offer

@app.get("/offers/{offer_id}", response_model=schemas.OfferResponse)
def read_offer(offer_id: int, db: Session = Depends(database.get_db)):
    offer = db.query(models.Offer).filter(models.Offer.id == offer_id).first()
    if offer is None:
        raise HTTPException(status_code=404, detail="Offer not found")
    return offer

@app.get("/offers/", response_model=List[schemas.OfferResponse])
def list_offers(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    offers = db.query(models.Offer).offset(skip).limit(limit).all()
    return offers

@app.put("/offers/{offer_id}", response_model=schemas.OfferResponse)
def update_offer(offer_id: int, offer_update: schemas.OfferUpdate, db: Session = Depends(database.get_db)):
    db_offer = db.query(models.Offer).filter(models.Offer.id == offer_id).first()
    if not db_offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    update_data = offer_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_offer, key, value)
    
    db.commit()
    db.refresh(db_offer)

    # Publish event
    events.publish_event("offer.updated", {
        "id": db_offer.id,
        "seller_id": db_offer.seller_id,
        "vin": db_offer.vin,
        "make": db_offer.make,
        "model": db_offer.model,
        "year": db_offer.year,
        "price": db_offer.price,
        "location": db_offer.location,
        "condition": db_offer.condition,
        "status": db_offer.status,
        "updated_at": db_offer.updated_at.isoformat() if db_offer.updated_at else None
    })

    return db_offer
