from fastapi import APIRouter, Depends, Query
from ..schemas.airport import AirportCreate, AirportUpdate, AirportResponse
from ..services.airport_service import AirportService
from ..dependencies import get_airport_service, require_admin

router = APIRouter(prefix="/api/airports", tags=["Airports"])

@router.get("/", response_model=list[AirportResponse])
async def list_airports(service: AirportService = Depends(get_airport_service)):
    return await service.get_all()

@router.get("/search", response_model=list[AirportResponse])
async def search_airports(q: str = Query(..., min_length=2), service: AirportService = Depends(get_airport_service)):
    return await service.search(q)

@router.get("/{airport_id}", response_model=AirportResponse)
async def get_airport(airport_id: int, service: AirportService = Depends(get_airport_service)):
    return await service.get_by_id(airport_id)

@router.post("/", response_model=AirportResponse, status_code=201)
async def create_airport(req: AirportCreate, _=Depends(require_admin), service: AirportService = Depends(get_airport_service)):
    return await service.create(req)

@router.put("/{airport_id}", response_model=AirportResponse)
async def update_airport(airport_id: int, req: AirportUpdate, _=Depends(require_admin), service: AirportService = Depends(get_airport_service)):
    return await service.update(airport_id, req)
