from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from . import models, schemas, database, events

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Purchase Service")

@app.post("/purchases/", response_model=schemas.PurchaseResponse)
def create_purchase(purchase: schemas.PurchaseCreate, db: Session = Depends(database.get_db)):
    db_purchase = models.Purchase(**purchase.model_dump())
    db.add(db_purchase)
    db.commit()
    db.refresh(db_purchase)
    
    events.publish_event("purchase.created", {
        "id": db_purchase.id,
        "buyer_id": db_purchase.buyer_id,
        "offer_id": db_purchase.offer_id,
        "amount": db_purchase.amount,
        "status": db_purchase.status,
        "buyer_details": db_purchase.buyer_details,
        "created_at": db_purchase.created_at.isoformat() if db_purchase.created_at else None
    })
    
    return db_purchase

@app.get("/purchases/{purchase_id}", response_model=schemas.PurchaseResponse)
def read_purchase(purchase_id: int, db: Session = Depends(database.get_db)):
    purchase = db.query(models.Purchase).filter(models.Purchase.id == purchase_id).first()
    if purchase is None:
        raise HTTPException(status_code=404, detail="Purchase not found")
    return purchase

@app.get("/purchases/", response_model=List[schemas.PurchaseResponse])
def list_purchases(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    purchases = db.query(models.Purchase).offset(skip).limit(limit).all()
    return purchases
