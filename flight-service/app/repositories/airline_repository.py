from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.airline import Airline

class AirlineRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> list[Airline]:
        result = await self.db.execute(select(Airline).where(Airline.is_active == True))
        return list(result.scalars().all())

    async def get_by_id(self, airline_id: int) -> Airline | None:
        result = await self.db.execute(select(Airline).where(Airline.id == airline_id))
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Airline | None:
        result = await self.db.execute(select(Airline).where(Airline.iata_code == code))
        return result.scalar_one_or_none()

    async def create(self, airline: Airline) -> Airline:
        self.db.add(airline)
        await self.db.commit()
        await self.db.refresh(airline)
        return airline

    async def update(self, airline: Airline) -> Airline:
        await self.db.commit()
        await self.db.refresh(airline)
        return airline
