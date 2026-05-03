from pydantic import BaseModel
from ..models.flight_seat import SeatStatus
from ..models.flight import CabinClass

class FlightSeatResponse(BaseModel):
    id: int
    flight_id: int
    seat_number: str
    cabin_class: CabinClass
    status: SeatStatus
    price: float
    is_window: bool
    is_aisle: bool
    is_extra_legroom: bool
    model_config = {"from_attributes": True}

class SeatUpdateRequest(BaseModel):
    status: SeatStatus
