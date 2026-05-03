from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.airport import Airport

class AirportRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> list[Airport]:
        result = await self.db.execute(select(Airport).where(Airport.is_active == True))
        return list(result.scalars().all())

    async def get_by_id(self, airport_id: int) -> Airport | None:
        result = await self.db.execute(select(Airport).where(Airport.id == airport_id))
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Airport | None:
        result = await self.db.execute(select(Airport).where(Airport.iata_code == code))
        return result.scalar_one_or_none()

    async def search(self, query: str) -> list[Airport]:
        q = f"%{query}%"
        result = await self.db.execute(
            select(Airport).where(
                Airport.is_active == True,
                or_(Airport.name.ilike(q), Airport.city.ilike(q), Airport.iata_code.ilike(q))
            ).limit(20)
        )
        return list(result.scalars().all())

    async def create(self, airport: Airport) -> Airport:
        self.db.add(airport)
        await self.db.commit()
        await self.db.refresh(airport)
        return airport

    async def update(self, airport: Airport) -> Airport:
        await self.db.commit()
        await self.db.refresh(airport)
        return airport
