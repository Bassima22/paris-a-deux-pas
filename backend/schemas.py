from pydantic import BaseModel, Field


class Plaque(BaseModel):
    external_id: int
    title: str = Field(min_length=1)
    address: str | None = None
    district: int = Field(ge=1, le=20)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    historical_text: str = Field(min_length=1)
    century: str | None = None
    period: str | None = None
    category: str | None = None


class SyncRequest(BaseModel):
    plaques: list[Plaque]