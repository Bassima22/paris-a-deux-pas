from fastapi import FastAPI
from db import get_connection
from psycopg.rows import dict_row
from schemas import SyncRequest
from sync_service import sync_plaques
from geo_service import find_nearby_places
from fastapi import Query
app = FastAPI(
    title="Paris à deux pas",
    version="0.1.0"
)


@app.get("/")
def home():
    return {"message": "Bienvenue à Paris à deux pas"}


@app.get("/places")
def get_places():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("""
                SELECT *
                FROM lieu
                ORDER BY id_lieu
            """)
            return cur.fetchall()


@app.post("/sync/plaques")
def synchronize(request: SyncRequest):
    return sync_plaques(request.plaques)

@app.get("/places/nearby")
def nearby_places(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
    limit: int = Query(default=5, ge=1, le=50)
):
    return find_nearby_places(latitude, longitude, limit)

from rag_service import answer_question
from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.post("/ask")
def ask(request: QuestionRequest):
    return answer_question(request.question)

from geocoding_service import geocode_address
from fastapi import HTTPException


@app.get("/geocode")
def geocode(address: str = Query(min_length=3)):
    result = geocode_address(address)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Address not found"
        )

    return result