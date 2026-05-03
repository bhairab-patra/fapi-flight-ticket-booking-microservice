import random
import string
from decimal import Decimal
from fastapi import HTTPException, status
import httpx

from ..config import settings
from ..models.booking import Booking, BookingPassenger, BookingStatus
from ..repositories.booking_repository import BookingRepository
from ..schemas.booking import BookingCreateRequest


def _generate_reference() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=8))


class BookingService:
    def __init__(self, repo: BookingRepository):
        self.repo = repo

    async def _get_flight(self, flight_id: int) -> dict:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"{settings.flight_service_url}/api/flights/{flight_id}")
            if resp.status_code == 404:
                raise HTTPException(status_code=404, detail="Flight not found")
            if resp.status_code != 200:
                raise HTTPException(status_code=502, detail="Flight service error")
            return resp.json()
        except httpx.ConnectError:
            raise HTTPException(status_code=503, detail="Flight service unavailable")

    def _calculate_total(self, flight: dict, cabin_class: str, passenger_count: int) -> Decimal:
        price_map = {
            "ECONOMY": "economy_price",
            "PREMIUM_ECONOMY": "premium_economy_price",
            "BUSINESS": "business_price",
            "FIRST": "first_class_price",
        }
        key = price_map.get(cabin_class.upper(), "economy_price")
        price = flight.get(key) or flight.get("economy_price", 0)
        return Decimal(str(price)) * passenger_count

    async def create(self, user_id: int, req: BookingCreateRequest) -> Booking:
        flight = await self._get_flight(req.flight_id)

        adult_count = sum(1 for p in req.passengers if not p.is_primary is False or True)
        # Count passengers
        passenger_count = len(req.passengers)
        total = self._calculate_total(flight, req.cabin_class, passenger_count)

        # Ensure unique reference
        reference = _generate_reference()
        while await self.repo.get_by_reference(reference):
            reference = _generate_reference()

        booking = Booking(
            booking_reference=reference,
            user_id=user_id,
            flight_id=req.flight_id,
            cabin_class=req.cabin_class.upper(),
            status=BookingStatus.PENDING,
            total_amount=total,
            currency="USD",
            adult_count=passenger_count,
            child_count=0,
            infant_count=0,
            contact_email=req.contact_email,
            contact_phone=req.contact_phone,
            special_requests=req.special_requests,
            passengers=[
                BookingPassenger(
                    first_name=p.first_name,
                    last_name=p.last_name,
                    date_of_birth=p.date_of_birth,
                    passport_number=p.passport_number,
                    nationality=p.nationality,
                    seat_number=p.seat_number,
                    cabin_class=req.cabin_class.upper(),
                    is_primary=p.is_primary,
                )
                for p in req.passengers
            ],
        )
        return await self.repo.create(booking)

    async def get_by_id(self, booking_id: int) -> Booking:
        booking = await self.repo.get_by_id(booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        return booking

    async def get_by_reference(self, reference: str) -> Booking:
        booking = await self.repo.get_by_reference(reference.upper())
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        return booking

    async def get_user_bookings(self, user_id: int) -> list[Booking]:
        return await self.repo.get_by_user_id(user_id)

    async def get_all(self, skip: int = 0, limit: int = 50) -> list[Booking]:
        return await self.repo.get_all(skip, limit)

    async def cancel(self, booking_id: int, user_id: int) -> Booking:
        booking = await self.get_by_id(booking_id)
        if booking.user_id != user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        if booking.status in (BookingStatus.CANCELLED, BookingStatus.REFUNDED):
            raise HTTPException(status_code=400, detail="Booking already cancelled")
        booking.status = BookingStatus.CANCELLED
        return await self.repo.update(booking)

    async def confirm(self, booking_id: int, payment_id: int) -> Booking:
        booking = await self.repo.get_by_id(booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        booking.status = BookingStatus.CONFIRMED
        booking.payment_id = payment_id
        return await self.repo.update(booking)
