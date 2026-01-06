import asyncio
import aiohttp
import random
import os
import time
import json
from faker import Faker

# --- Configuration ---
TOTAL_RECORDS = int(os.getenv("TOTAL_RECORDS", "10000"))
OFFER_SERVICE_URL = os.getenv("OFFER_SERVICE_URL", "http://localhost:8001")
PURCHASE_SERVICE_URL = os.getenv("PURCHASE_SERVICE_URL", "http://localhost:8002")
TRANSPORT_SERVICE_URL = os.getenv("TRANSPORT_SERVICE_URL", "http://localhost:8003")

fake = Faker()

# Real Vehicle Data
VEHICLES = {
    "Toyota": ["Camry", "Corolla", "RAV4", "Highlander", "Tacoma", "Tundra"],
    "Honda": ["Civic", "Accord", "CR-V", "Pilot", "Odyssey"],
    "Ford": ["F-150", "Mustang", "Explorer", "Escape", "Bronco"],
    "Chevrolet": ["Silverado", "Equinox", "Malibu", "Tahoe", "Suburban"],
    "BMW": ["3 Series", "5 Series", "X3", "X5", "M3"],
    "Mercedes-Benz": ["C-Class", "E-Class", "S-Class", "GLC", "GLE"],
    "Tesla": ["Model S", "Model 3", "Model X", "Model Y"],
    "Hyundai": ["Elantra", "Sonata", "Tucson", "Santa Fe"],
    "Kia": ["Forte", "K5", "Sportage", "Sorento", "Telluride"],
    "Subaru": ["Outback", "Forester", "Crosstrek", "Impreza"]
}

OFFER_STATUSES = ["active", "sold", "cancelled"]
PURCHASE_STATUSES = ["pending", "completed", "cancelled"]
TRANSPORT_STATUSES = ["scheduled", "in_transit", "delivered", "cancelled"]

async def create_offer(session):
    make = random.choice(list(VEHICLES.keys()))
    model = random.choice(VEHICLES[make])
    
    payload = {
        "seller_id": str(random.randint(1, 50)),
        "vin": fake.bothify(text='??#??##?#??######').upper(),
        "year": random.randint(2010, 2024),
        "make": make,
        "model": model,
        "trim": random.choice(["LE", "XLE", "Sport", "Limited", "Touring", "S", "SE", "SEL"]),
        "mileage": random.randint(0, 150000),
        "price": round(random.uniform(5000, 80000), 2),
        "currency": "USD",
        "location": fake.city(),
        "condition": random.choice(["New", "Used", "Certified Pre-Owned"]),
        "status": random.choice(OFFER_STATUSES)
    }
    try:
        async with session.post(f"{OFFER_SERVICE_URL}/offers/", json=payload) as resp:
            if resp.status in [200, 201]:
                return await resp.json()
            else:
                print(f"Error creating offer: {await resp.text()}")
    except Exception as e:
        print(f"Error creating offer: {e}")
    return None

async def create_purchase(session, offer):
    if offer["status"] != "active":
        return None

    payload = {
        "buyer_id": str(random.randint(51, 100)),
        "offer_id": offer["id"],
        "amount": offer["price"],
        "currency": "USD",
        "status": random.choice(PURCHASE_STATUSES),
        "buyer_details": json.dumps({"name": fake.name(), "email": fake.email()})
    }
    try:
        async with session.post(f"{PURCHASE_SERVICE_URL}/purchases/", json=payload) as resp:
             if resp.status in [200, 201]:
                return await resp.json()
             else:
                print(f"Error creating purchase: {await resp.text()}")
    except Exception as e:
        print(f"Error creating purchase: {e}")
    return None

async def create_transport(session, purchase):
    if purchase["status"] != "completed":
        return None
        
    payload = {
        "carrier_id": str(random.randint(101, 150)),
        "purchase_id": purchase["id"],
        "pickup_location": fake.city(), # Simplification: In real app, this would be offer location
        "delivery_location": fake.city(),
        "status": random.choice(TRANSPORT_STATUSES),
        "schedule_date": fake.date_time_this_year().isoformat()
    }
    try:
        async with session.post(f"{TRANSPORT_SERVICE_URL}/transports/", json=payload) as resp:
            if resp.status in [200, 201]:
                return await resp.json()
            else:
                print(f"Error creating transport: {await resp.text()}")
    except Exception as e:
        print(f"Error creating transport: {e}")
    return None

async def main():
    print(f"Starting data generation... Target: {TOTAL_RECORDS} Offers")
    start_time = time.time()
    
    offers_created = 0
    purchases_created = 0
    transports_created = 0

    async with aiohttp.ClientSession() as session:
        tasks = []
        # Batch processing to avoid overwhelming local services
        BATCH_SIZE = 50
        
        for i in range(0, TOTAL_RECORDS, BATCH_SIZE):
            batch_offers = []
            for _ in range(BATCH_SIZE):
                if offers_created >= TOTAL_RECORDS: break
                batch_offers.append(create_offer(session))
            
            results = await asyncio.gather(*batch_offers)
            
            valid_offers = [r for r in results if r]
            offers_created += len(valid_offers)
            
            # Create downstream entities
            p_tasks = []
            for offer in valid_offers:
                # 30% chance of purchase
                if random.random() < 0.3:
                    p_tasks.append(create_purchase(session, offer))
            
            if p_tasks:
                p_results = await asyncio.gather(*p_tasks)
                valid_purchases = [p for p in p_results if p]
                purchases_created += len(valid_purchases)
                
                t_tasks = []
                for purchase in valid_purchases:
                    # 70% chance of transport if purchased
                    if random.random() < 0.7:
                        t_tasks.append(create_transport(session, purchase))
                
                if t_tasks:
                    t_results = await asyncio.gather(*t_tasks)
                    transports_created += len([t for t in t_results if t])

            print(f"Created {offers_created} offers...")
            
    print(f"Total Offers Created: {offers_created}")
    print(f"Total Purchases Created: {purchases_created}")
    print(f"Total Transports Created: {transports_created}")
    print(f"Data generation completed in {round(time.time() - start_time, 2)} seconds.")

if __name__ == "__main__":
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
