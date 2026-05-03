from fastapi import HTTPException
from ..models.airport import Airport
from ..repositories.airport_repository import AirportRepository
from ..schemas.airport import AirportCreate, AirportUpdate

class AirportService:
    def __init__(self, repo: AirportRepository):
        self.repo = repo

    async def get_all(self) -> list[Airport]:
        return await self.repo.get_all()

    async def get_by_id(self, airport_id: int) -> Airport:
        a = await self.repo.get_by_id(airport_id)
        if not a:
            raise HTTPException(status_code=404, detail="Airport not found")
        return a

    async def search(self, query: str) -> list[Airport]:
        return await self.repo.search(query)

    async def create(self, req: AirportCreate) -> Airport:
        existing = await self.repo.get_by_code(req.iata_code)
        if existing:
            raise HTTPException(status_code=409, detail=f"Airport {req.iata_code} already exists")
        airport = Airport(**req.model_dump())
        return await self.repo.create(airport)

    async def update(self, airport_id: int, req: AirportUpdate) -> Airport:
        airport = await self.get_by_id(airport_id)
        for field, value in req.model_dump(exclude_none=True).items():
            setattr(airport, field, value)
        return await self.repo.update(airport)
