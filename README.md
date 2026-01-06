# Centralized Search Platform

A microservices-based search platform for an automotive marketplace.

## Architecture
- **Services**: Offer, Purchase, Transport (Python/FastAPI)
- **Search**: Elasticsearch + Python/FastAPI (Aggregator)
- **Events**: RabbitMQ for async data synchronization
- **Storage**: PostgreSQL (Primary), Elasticsearch (Search Index)
- **Frontend**: React (Vite)

## Prerequisites
- Docker Desktop

## How to Run
1. Navigate to the project root.
2. Run `docker-compose up -d --build`.
   - This starts all services (ES, Postgres, RabbitMQ, 4 Microservices, Frontend).
   - Wait for about 30-60 seconds for services to initialize and connect.

## Verification & Usage

### 1. Manual Testing via UI
- Open [http://localhost:3000](http://localhost:3000).
- Select a Role (e.g., **Seller**, **Buyer**, **Carrier**, **Agent**).
- Enter an ID (e.g., `1`).
- Search for a term (e.g., "Honda" or empty for all).
- Observe results filtered by the selected role.

### 2. Generate Data (Automation)
Run the automation script to populate the system with 10M records (configurable).

**Note**: By default, the script generates 1000 records for quick testing. To generate 10M, update `generate_data.py` or set environment variable `TOTAL_RECORDS=6000000`.

**Run from Host (requires Python 3.11+)**:
```bash
pip install -r automation/requirements.txt
python automation/generate_data.py
```

**Run via Docker**:
You can use `docker run` connecting to the network, or attach to one of the service containers.

### 3. Kubernetes Deployment
Manifests are located in `k8s/deployment.yaml`.
```bash
kubectl apply -f k8s/deployment.yaml
```

## API Guidelines
- **Offer Service**: `http://localhost:8001/offers/`
- **Purchase Service**: `http://localhost:8002/purchases/`
- **Transport Service**: `http://localhost:8003/transports/`
- **Search Service**: `http://localhost:8004/search`

## Development Notes
- **Event Driven**: Creating an Offer triggers an event. The Search Service listens and indexes it. Same for Purchases and Transports.
- **RBAC**: Implemented in Search Service.
    - Seller: Own offers only.
    - Buyer: Active offers + Own purchases.
    - Carrier: Transports + Vehicle info.
    - Agent: All data.
