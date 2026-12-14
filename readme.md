# Paris à deux pas

Discover the history hidden around every corner of Paris.

Paris à deux pas is a location-based AI-powered historical
tourism assistant that helps visitors discover nearby historical
places and explore their stories through natural-language questions.

The project currently covers the 4th arrondissement of Paris.

## Features

- Address-based search and browser geolocation
- Location-based historical recommendations
- Interactive map
- French and English interface
- Multilingual semantic search
- Retrieval-Augmented Generation (RAG)
- Historical answers grounded in public data sources
- Automated data synchronization using n8n
- Data quality analysis using Pandas

## Architecture

The project follows a modular monolith architecture with
an independent automation component.

### Automated data ingestion

Paris Open Data
→ n8n
→ JavaScript transformation and validation
→ FastAPI
→ PostgreSQL

### AI-powered historical assistant

User question
→ Multilingual embeddings
→ PostgreSQL / pgvector
→ Semantic retrieval
→ Gemini
→ Answer with sources

### Geographic recommendations

User location
→ Geographic coordinates
→ Haversine distance calculation
→ Ranked historical recommendations

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Streamlit, CSS |
| Database | PostgreSQL |
| Vector storage | pgvector |
| Automation | n8n |
| Data analysis | Pandas |
| Data transformation | Python, JavaScript |
| Embeddings | Sentence Transformers |
| LLM | Google Gemini |
| Infrastructure | Docker, Docker Compose |
| Input validation | Pydantic |
| Database driver | Psycopg |

## Engineering Decisions

- Separation of data ingestion from user requests.
- Modular monolith rather than microservices.
- Deterministic geographic calculations rather than AI.
- Incremental and idempotent data synchronization.
- API-based communication between n8n and the backend.
- Unified relational and vector storage.
- Source-grounded AI answers.
- Persistent Docker volumes.
- Environment-based secrets management.

## Project Structure

```text
paris-a-deux-pas/
├── backend/
├── frontend/
├── automation/
├── database/
├── data/
├── docs/
├── tests/
├── .streamlit/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Getting Started

### Prerequisites

- Docker Desktop
- Docker Compose
- Python 3.12
- A Gemini API key

### Configuration

Copy `.env.example` to `.env` and configure your credentials.

### Start the infrastructure

```bash
docker compose up -d --build
```

### Initialize the database

From PowerShell:

```powershell
Get-Content database/schema.sql -Raw | docker compose exec -T database psql -U paris_user -d paris_db -v ON_ERROR_STOP=1
```

### API documentation

http://localhost:8000/docs

### n8n

http://localhost:5678

Import the workflow located in `automation/` and execute it
to populate the historical database.

### Generate document embeddings

```bash
docker compose exec backend python index_documents.py
```

### Launch the frontend

```bash
pip install -r frontend/requirements.txt
python -m streamlit run frontend/app.py
```

Open http://localhost:8501.

## Data Source

Paris Open Data — Plaques commémoratives

https://opendata.paris.fr/explore/dataset/plaques_commemoratives/

## Current Limitations and Future Improvements

- Geographic coverage limited to the 4th arrondissement.
- Automatic embedding regeneration.
- Persistent synchronization monitoring.
- Synchronization endpoint authentication.
- Automated testing and CI/CD.
- Improved citation verification.
- Personalized itineraries based on interests and available time.

## Author

Bassima Karaki

Double-degree engineering student at École Centrale de Nantes.