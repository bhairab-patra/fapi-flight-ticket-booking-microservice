from datetime import date
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.flight import Flight, FlightStatus
from ..models.route import Route
from ..models.airport import Airport

class FlightRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, flight_id: int) -> Flight | None:
        result = await self.db.execute(select(Flight).where(Flight.id == flight_id))
        return result.scalar_one_or_none()

    async def get_by_flight_number(self, number: str) -> list[Flight]:
        result = await self.db.execute(select(Flight).where(Flight.flight_number == number))
        return list(result.scalars().all())

    async def search_flights(
        self,
        origin_code: str,
        destination_code: str,
        departure_date: date,
    ) -> list[Flight]:
        origin_sub = select(Airport.id).where(Airport.iata_code == origin_code).scalar_subquery()
        dest_sub = select(Airport.id).where(Airport.iata_code == destination_code).scalar_subquery()
        route_sub = (
            select(Route.id)
            .where(Route.origin_airport_id == origin_sub, Route.destination_airport_id == dest_sub)
            .scalar_subquery()
        )
        result = await self.db.execute(
            select(Flight).where(
                Flight.route_id == route_sub,
                Flight.is_active == True,
                Flight.status.in_([FlightStatus.SCHEDULED, FlightStatus.BOARDING]),
                func.date(Flight.departure_time) == departure_date,
            ).order_by(Flight.departure_time)
        )
        return list(result.scalars().all())

    async def get_all(self, skip: int = 0, limit: int = 50) -> list[Flight]:
        result = await self.db.execute(select(Flight).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def create(self, flight: Flight) -> Flight:
        self.db.add(flight)
        await self.db.commit()
        await self.db.refresh(flight)
        return flight

    async def update(self, flight: Flight) -> Flight:
        await self.db.commit()
        await self.db.refresh(flight)
        return flight
