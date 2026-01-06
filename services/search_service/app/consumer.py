import pika
import json
import os
import threading
import requests
from .es_client import index_document

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
EXCHANGE_NAME = "search.exchange"
QUEUE_NAME = "search.queue"

# Service URLs for enrichment (Internal Docker Network)
OFFER_SERVICE_URL = os.getenv("OFFER_SERVICE_URL", "http://offer_service:8000/offers")
PURCHASE_SERVICE_URL = os.getenv("PURCHASE_SERVICE_URL", "http://purchase_service:8000/purchases")

def enrich_data(doc_type, data):
    """
    Enriches document with vehicle details if missing.
    """
    try:
        offer_data = None
        
        if doc_type == "purchase":
            offer_id = data.get("offer_id")
            if offer_id:
                # Fetch Offer details
                resp = requests.get(f"{OFFER_SERVICE_URL}/{offer_id}", timeout=2)
                if resp.status_code == 200:
                    offer_data = resp.json()

        elif doc_type == "transport":
            purchase_id = data.get("purchase_id")
            if purchase_id:
                # 1. Fetch Purchase to get Offer ID
                p_resp = requests.get(f"{PURCHASE_SERVICE_URL}/{purchase_id}", timeout=2)
                if p_resp.status_code == 200:
                    purchase_data = p_resp.json()
                    offer_id = purchase_data.get("offer_id")
                    
                    # 2. Fetch Offer details
                    if offer_id:
                        o_resp = requests.get(f"{OFFER_SERVICE_URL}/{offer_id}", timeout=2)
                        if o_resp.status_code == 200:
                            offer_data = o_resp.json()

        # Merge relevant fields if found
        if offer_data:
            fields_to_copy = ["vin", "make", "model", "year", "location"]
            for field in fields_to_copy:
                if field in offer_data:
                    data[field] = offer_data[field]
            print(f"Enriched {doc_type} {data.get('id')} with {offer_data.get('make')} {offer_data.get('model')}")
            
    except Exception as e:
        print(f"Enrichment failed for {doc_type} {data.get('id')}: {e}")
    
    return data

def callback(ch, method, properties, body):
    try:
        data = json.loads(body)
        routing_key = method.routing_key
        
        doc_type = routing_key.split('.')[0] # offer, purchase, transport
        data['doc_type'] = doc_type
        
        # Enrich data for cross-entity search
        if doc_type in ["purchase", "transport"]:
            data = enrich_data(doc_type, data)

        print(f"Indexing {doc_type}: {data.get('id')}")
        index_document(data)
        
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print(f"Error processing message: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

def start_consuming():
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type='topic', durable=True)
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        
        # Bind queue to all relevant topics
        channel.queue_bind(exchange=EXCHANGE_NAME, queue=QUEUE_NAME, routing_key="offer.#")
        channel.queue_bind(exchange=EXCHANGE_NAME, queue=QUEUE_NAME, routing_key="purchase.#")
        channel.queue_bind(exchange=EXCHANGE_NAME, queue=QUEUE_NAME, routing_key="transport.#")
        
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
        
        print("Waiting for messages...")
        channel.start_consuming()
    except Exception as e:
        print(f"Connection failed: {e}")

def run_consumer_thread():
    t = threading.Thread(target=start_consuming)
    t.daemon = True
    t.start()
