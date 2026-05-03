from datetime import date
from fastapi import HTTPException
from ..models.flight import Flight
from ..models.flight_seat import FlightSeat, SeatStatus
from ..models.route import Route
from ..repositories.flight_repository import FlightRepository
from ..repositories.seat_repository import SeatRepository
from ..repositories.airport_repository import AirportRepository
from ..repositories.airline_repository import AirlineRepository
from ..schemas.flight import FlightCreate, FlightUpdate, FlightDetailResponse

class FlightService:
    def __init__(self, flight_repo: FlightRepository, seat_repo: SeatRepository,
                 airport_repo: AirportRepository, airline_repo: AirlineRepository):
        self.flight_repo = flight_repo
        self.seat_repo = seat_repo
        self.airport_repo = airport_repo
        self.airline_repo = airline_repo

    async def get_by_id(self, flight_id: int) -> Flight:
        f = await self.flight_repo.get_by_id(flight_id)
        if not f:
            raise HTTPException(status_code=404, detail="Flight not found")
        return f

    async def search(self, origin: str, destination: str, departure_date: date) -> list[Flight]:
        return await self.flight_repo.search_flights(origin, destination, departure_date)

    async def get_all(self, skip: int = 0, limit: int = 50) -> list[Flight]:
        return await self.flight_repo.get_all(skip, limit)

    async def create(self, req: FlightCreate) -> Flight:
        flight = Flight(**req.model_dump())
        return await self.flight_repo.create(flight)

    async def update(self, flight_id: int, req: FlightUpdate) -> Flight:
        flight = await self.get_by_id(flight_id)
        for field, value in req.model_dump(exclude_none=True).items():
            setattr(flight, field, value)
        return await self.flight_repo.update(flight)

    async def get_seats(self, flight_id: int) -> list[FlightSeat]:
        await self.get_by_id(flight_id)
        return await self.seat_repo.get_by_flight(flight_id)

    async def update_seat_status(self, flight_id: int, seat_number: str, status: SeatStatus) -> FlightSeat:
        seat = await self.seat_repo.get_by_flight_and_number(flight_id, seat_number)
        if not seat:
            raise HTTPException(status_code=404, detail="Seat not found")
        seat.status = status
        return await self.seat_repo.update(seat)
