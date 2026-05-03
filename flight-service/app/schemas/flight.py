from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel
from ..models.flight import FlightStatus, CabinClass

class FlightCreate(BaseModel):
    flight_number: str
    airline_id: int
    route_id: int
    aircraft_id: int
    departure_time: datetime
    arrival_time: datetime
    duration_minutes: int
    economy_price: Decimal
    premium_economy_price: Decimal | None = None
    business_price: Decimal | None = None
    first_class_price: Decimal | None = None
    available_economy_seats: int = 0
    available_business_seats: int = 0
    available_first_seats: int = 0

class FlightUpdate(BaseModel):
    status: FlightStatus | None = None
    economy_price: Decimal | None = None
    business_price: Decimal | None = None
    first_class_price: Decimal | None = None
    available_economy_seats: int | None = None
    available_business_seats: int | None = None
    available_first_seats: int | None = None
    is_active: bool | None = None

class FlightResponse(BaseModel):
    id: int
    flight_number: str
    airline_id: int
    route_id: int
    departure_time: datetime
    arrival_time: datetime
    duration_minutes: int
    status: FlightStatus
    economy_price: Decimal
    premium_economy_price: Decimal | None
    business_price: Decimal | None
    first_class_price: Decimal | None
    available_economy_seats: int
    available_business_seats: int
    available_first_seats: int
    is_active: bool
    model_config = {"from_attributes": True}

class FlightDetailResponse(FlightResponse):
    airline_name: str | None = None
    airline_code: str | None = None
    origin_code: str | None = None
    origin_city: str | None = None
    destination_code: str | None = None
    destination_city: str | None = None
