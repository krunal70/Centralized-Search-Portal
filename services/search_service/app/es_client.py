from elasticsearch import Elasticsearch
import os
import time

ES_HOST = os.getenv("ELASTICSEARCH_HOSTS", "http://elasticsearch:9200")

es = Elasticsearch(hosts=[ES_HOST])

INDEX_NAME = "oms_search"

MAPPING = {
    "mappings": {
        "properties": {
            "doc_type": {"type": "keyword"},
            "id": {"type": "keyword"},
            "original_id": {"type": "long"},
            
            # Common entities
            "vin": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
            "make": {"type": "text"},
            "model": {"type": "text"},
            "year": {"type": "integer"},
            "status": {"type": "keyword"},
            
            # IDs for RBAC
            "seller_id": {"type": "long"},
            "buyer_id": {"type": "long"},
            "carrier_id": {"type": "long"},
            
            # Offer specifics
            "price": {"type": "double"},
            "location": {"type": "text"},
            "condition": {"type": "text"},
            
            # Purchase specifics
            "offer_id": {"type": "long"},
            "amount": {"type": "double"},
            
            # Transport specifics
            "purchase_id": {"type": "long"},
            "pickup_location": {"type": "text"},
            "delivery_location": {"type": "text"},
            "schedule_date": {"type": "date"},

            "created_at": {"type": "date"},
            "updated_at": {"type": "date"}
        }
    }
}

def init_es():
    # Wait for ES to be ready
    for _ in range(30):
        try:
            if es.ping():
                break
            time.sleep(2)
        except:
            time.sleep(2)
    
    if not es.indices.exists(index=INDEX_NAME):
        es.indices.create(index=INDEX_NAME, body=MAPPING)
        print(f"Index {INDEX_NAME} created.")

def index_document(doc):
    # Create a unique ID for ES: doc_type + original_id
    es_id = f"{doc['doc_type']}_{doc.get('id')}"
    # Standardize 'id' to 'original_id' for storage if needed, or keep both.
    doc['original_id'] = doc.pop('id') 
    
    response = es.index(index=INDEX_NAME, id=es_id, document=doc)
    return response

def search_documents(query_body):
    return es.search(index=INDEX_NAME, body=query_body)
