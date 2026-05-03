from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, EmailStr
from ..models.booking import BookingStatus


class PassengerInput(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: str | None = None
    passport_number: str | None = None
    nationality: str | None = None
    seat_number: str | None = None
    is_primary: bool = False


class BookingCreateRequest(BaseModel):
    flight_id: int
    cabin_class: str = "ECONOMY"
    passengers: list[PassengerInput]
    contact_email: EmailStr
    contact_phone: str | None = None
    special_requests: str | None = None


class PassengerResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    date_of_birth: str | None
    passport_number: str | None
    nationality: str | None
    seat_number: str | None
    cabin_class: str
    is_primary: bool

    model_config = {"from_attributes": True}


class BookingResponse(BaseModel):
    id: int
    booking_reference: str
    user_id: int
    flight_id: int
    cabin_class: str
    status: BookingStatus
    total_amount: Decimal
    currency: str
    adult_count: int
    child_count: int
    infant_count: int
    contact_email: str
    contact_phone: str | None
    special_requests: str | None
    payment_id: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class BookingDetailResponse(BookingResponse):
    passengers: list[PassengerResponse] = []


class BookingCancelRequest(BaseModel):
    reason: str | None = None
