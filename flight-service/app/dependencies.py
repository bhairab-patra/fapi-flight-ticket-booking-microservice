from fastapi import Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from .database import get_db
from .repositories import AirlineRepository, AirportRepository, FlightRepository, SeatRepository
from .services import AirlineService, AirportService, FlightService

async def get_airline_service(db: AsyncSession = Depends(get_db)) -> AirlineService:
    return AirlineService(AirlineRepository(db))

async def get_airport_service(db: AsyncSession = Depends(get_db)) -> AirportService:
    return AirportService(AirportRepository(db))

async def get_flight_service(db: AsyncSession = Depends(get_db)) -> FlightService:
    return FlightService(
        FlightRepository(db), SeatRepository(db),
        AirportRepository(db), AirlineRepository(db)
    )

async def require_admin(x_auth_role: str = Header(default="USER")) -> str:
    if x_auth_role != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin access required")
    return x_auth_role
