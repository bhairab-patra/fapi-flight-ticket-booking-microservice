from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel

class FlightSearchRequest(BaseModel):
    origin: str
    destination: str
    departure_date: date
    cabin_class: str = "ECONOMY"
    adults: int = 1
    children: int = 0
    infants: int = 0
    sort_by: str = "price"  # price | duration | departure
    sort_order: str = "asc"

class FlightSearchResult(BaseModel):
    flight_id: int
    flight_number: str
    airline_id: int
    departure_time: datetime
    arrival_time: datetime
    duration_minutes: int
    origin_code: str | None = None
    destination_code: str | None = None
    cabin_class: str
    price_per_adult: Decimal
    total_price: Decimal
    available_seats: int
    stops: int = 0
    status: str

class SearchResponse(BaseModel):
    results: list[FlightSearchResult]
    total: int
    origin: str
    destination: str
    departure_date: date
    cabin_class: str
    passengers: int
