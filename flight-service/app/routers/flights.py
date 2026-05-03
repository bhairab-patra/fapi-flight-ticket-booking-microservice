from datetime import date
from fastapi import APIRouter, Depends, Query
from ..schemas.flight import FlightCreate, FlightUpdate, FlightResponse
from ..schemas.flight_seat import FlightSeatResponse, SeatUpdateRequest
from ..services.flight_service import FlightService
from ..dependencies import get_flight_service, require_admin

router = APIRouter(prefix="/api/flights", tags=["Flights"])

@router.get("/", response_model=list[FlightResponse])
async def list_flights(skip: int = 0, limit: int = 50, service: FlightService = Depends(get_flight_service)):
    return await service.get_all(skip, limit)

@router.get("/search", response_model=list[FlightResponse])
async def search_flights(
    origin: str = Query(..., description="Origin IATA code, e.g. DEL"),
    destination: str = Query(..., description="Destination IATA code, e.g. BOM"),
    departure_date: date = Query(...),
    service: FlightService = Depends(get_flight_service),
):
    return await service.search(origin, destination, departure_date)

@router.get("/{flight_id}", response_model=FlightResponse)
async def get_flight(flight_id: int, service: FlightService = Depends(get_flight_service)):
    return await service.get_by_id(flight_id)

@router.get("/{flight_id}/seats", response_model=list[FlightSeatResponse])
async def get_flight_seats(flight_id: int, service: FlightService = Depends(get_flight_service)):
    return await service.get_seats(flight_id)

@router.post("/", response_model=FlightResponse, status_code=201)
async def create_flight(req: FlightCreate, _=Depends(require_admin), service: FlightService = Depends(get_flight_service)):
    return await service.create(req)

@router.put("/{flight_id}", response_model=FlightResponse)
async def update_flight(flight_id: int, req: FlightUpdate, _=Depends(require_admin), service: FlightService = Depends(get_flight_service)):
    return await service.update(flight_id, req)

@router.patch("/{flight_id}/seats/{seat_number}", response_model=FlightSeatResponse)
async def update_seat(flight_id: int, seat_number: str, req: SeatUpdateRequest, _=Depends(require_admin), service: FlightService = Depends(get_flight_service)):
    return await service.update_seat_status(flight_id, seat_number, req.status)
