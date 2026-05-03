from fastapi import APIRouter, Depends
from ..schemas.airline import AirlineCreate, AirlineUpdate, AirlineResponse
from ..services.airline_service import AirlineService
from ..dependencies import get_airline_service, require_admin

router = APIRouter(prefix="/api/airlines", tags=["Airlines"])

@router.get("/", response_model=list[AirlineResponse])
async def list_airlines(service: AirlineService = Depends(get_airline_service)):
    return await service.get_all()

@router.get("/{airline_id}", response_model=AirlineResponse)
async def get_airline(airline_id: int, service: AirlineService = Depends(get_airline_service)):
    return await service.get_by_id(airline_id)

@router.post("/", response_model=AirlineResponse, status_code=201)
async def create_airline(req: AirlineCreate, _=Depends(require_admin), service: AirlineService = Depends(get_airline_service)):
    return await service.create(req)

@router.put("/{airline_id}", response_model=AirlineResponse)
async def update_airline(airline_id: int, req: AirlineUpdate, _=Depends(require_admin), service: AirlineService = Depends(get_airline_service)):
    return await service.update(airline_id, req)
