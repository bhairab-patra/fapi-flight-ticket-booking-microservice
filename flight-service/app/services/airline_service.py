from fastapi import HTTPException, status
from ..models.airline import Airline
from ..repositories.airline_repository import AirlineRepository
from ..schemas.airline import AirlineCreate, AirlineUpdate

class AirlineService:
    def __init__(self, repo: AirlineRepository):
        self.repo = repo

    async def get_all(self) -> list[Airline]:
        return await self.repo.get_all()

    async def get_by_id(self, airline_id: int) -> Airline:
        a = await self.repo.get_by_id(airline_id)
        if not a:
            raise HTTPException(status_code=404, detail="Airline not found")
        return a

    async def create(self, req: AirlineCreate) -> Airline:
        existing = await self.repo.get_by_code(req.iata_code)
        if existing:
            raise HTTPException(status_code=409, detail=f"Airline with code {req.iata_code} already exists")
        airline = Airline(**req.model_dump())
        return await self.repo.create(airline)

    async def update(self, airline_id: int, req: AirlineUpdate) -> Airline:
        airline = await self.get_by_id(airline_id)
        for field, value in req.model_dump(exclude_none=True).items():
            setattr(airline, field, value)
        return await self.repo.update(airline)
