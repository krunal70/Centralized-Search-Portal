from fastapi import FastAPI, HTTPException, Query
from typing import Optional
from .es_client import init_es, search_documents
from .consumer import run_consumer_thread
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Search Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    init_es()
    run_consumer_thread()

@app.get("/search")
async def search(
    q: Optional[str] = None,
    make: Optional[str] = None,
    year: Optional[int] = None,
    user_role: str = Query(..., regex="^(Seller|Buyer|Carrier|Agent)$"),
    user_id: int = Query(...),
    skip: int = 0,
    limit: int = 50
):
    must_clauses = []
    filter_clauses = []
    should_clauses = []
    
    # Text Search
    if q:
        must_clauses.append({
            "multi_match": {
                "query": q,
                "fields": ["vin", "make", "model", "location", "condition", "pickup_location", "delivery_location"],
                "fuzziness": "AUTO"
            }
        })
    else:
        must_clauses.append({"match_all": {}})

    # Explicit Filters
    if make:
        filter_clauses.append({"match": {"make": make}}) 
    
    if year:
        filter_clauses.append({"term": {"year": year}})

    # RBAC Logic
    if user_role == "Seller":
        filter_clauses.append({"term": {"doc_type": "offer"}})
        filter_clauses.append({"term": {"seller_id": user_id}})
        
    elif user_role == "Buyer":
        rbac_bool = {
            "bool": {
                "should": [
                    {
                        "bool": {
                            "must": [
                                {"term": {"doc_type": "offer"}},
                                {"term": {"status": "active"}}
                            ]
                        }
                    },
                    {
                        "bool": {
                            "must": [
                                {"term": {"doc_type": "purchase"}},
                                {"term": {"buyer_id": user_id}}
                            ]
                        }
                    }
                ],
                "minimum_should_match": 1
            }
        }
        filter_clauses.append(rbac_bool)

    elif user_role == "Carrier":
        filter_clauses.append({"term": {"doc_type": "transport"}})
        filter_clauses.append({"term": {"carrier_id": user_id}})

    elif user_role == "Agent":
        pass

    query_body = {
        "query": {
            "bool": {
                "must": must_clauses,
                "filter": filter_clauses
            }
        },
        "from": skip,
        "size": limit
    }

    try:
        results = search_documents(query_body)
        return {
            "total": results['hits']['total']['value'],
            "hits": [h['_source'] for h in results['hits']['hits']]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
