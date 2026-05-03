from datetime import datetime
from pydantic import BaseModel

class AirportCreate(BaseModel):
    iata_code: str
    name: str
    city: str
    country: str
    country_code: str
    timezone: str
    latitude: float | None = None
    longitude: float | None = None

class AirportUpdate(BaseModel):
    name: str | None = None
    city: str | None = None
    timezone: str | None = None
    is_active: bool | None = None

class AirportResponse(BaseModel):
    id: int
    iata_code: str
    name: str
    city: str
    country: str
    country_code: str
    timezone: str
    latitude: float | None
    longitude: float | None
    is_active: bool
    model_config = {"from_attributes": True}
