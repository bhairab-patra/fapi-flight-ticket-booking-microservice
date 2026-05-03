from datetime import datetime
from pydantic import BaseModel

class AirlineCreate(BaseModel):
    iata_code: str
    name: str
    country: str
    logo_url: str | None = None

class AirlineUpdate(BaseModel):
    name: str | None = None
    country: str | None = None
    logo_url: str | None = None
    is_active: bool | None = None

class AirlineResponse(BaseModel):
    id: int
    iata_code: str
    name: str
    country: str
    logo_url: str | None
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}
