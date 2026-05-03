from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.flight_seat import FlightSeat, SeatStatus
from ..models.flight import CabinClass

class SeatRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_flight(self, flight_id: int) -> list[FlightSeat]:
        result = await self.db.execute(select(FlightSeat).where(FlightSeat.flight_id == flight_id))
        return list(result.scalars().all())

    async def get_available_by_flight_class(self, flight_id: int, cabin_class: CabinClass) -> list[FlightSeat]:
        result = await self.db.execute(
            select(FlightSeat).where(
                FlightSeat.flight_id == flight_id,
                FlightSeat.cabin_class == cabin_class,
                FlightSeat.status == SeatStatus.AVAILABLE,
            )
        )
        return list(result.scalars().all())

    async def get_by_id(self, seat_id: int) -> FlightSeat | None:
        result = await self.db.execute(select(FlightSeat).where(FlightSeat.id == seat_id))
        return result.scalar_one_or_none()

    async def get_by_flight_and_number(self, flight_id: int, seat_number: str) -> FlightSeat | None:
        result = await self.db.execute(
            select(FlightSeat).where(FlightSeat.flight_id == flight_id, FlightSeat.seat_number == seat_number)
        )
        return result.scalar_one_or_none()

    async def create(self, seat: FlightSeat) -> FlightSeat:
        self.db.add(seat)
        await self.db.commit()
        await self.db.refresh(seat)
        return seat

    async def create_many(self, seats: list[FlightSeat]) -> None:
        for seat in seats:
            self.db.add(seat)
        await self.db.commit()

    async def update(self, seat: FlightSeat) -> FlightSeat:
        await self.db.commit()
        await self.db.refresh(seat)
        return seat
