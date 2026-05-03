from fastapi import APIRouter, Query
from datetime import date
from .schemas import FlightSearchRequest, SearchResponse
from .service import SearchService

router = APIRouter(prefix="/api/search", tags=["Flight Search"])
_service = SearchService()

@router.get("/flights", response_model=SearchResponse, summary="Search available flights")
async def search_flights(
    origin: str = Query(..., description="Origin IATA code (e.g. DEL)"),
    destination: str = Query(..., description="Destination IATA code (e.g. BOM)"),
    departure_date: date = Query(...),
    cabin_class: str = Query("ECONOMY", pattern="^(ECONOMY|PREMIUM_ECONOMY|BUSINESS|FIRST)$"),
    adults: int = Query(1, ge=1, le=9),
    children: int = Query(0, ge=0, le=9),
    sort_by: str = Query("price", pattern="^(price|duration|departure)$"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$"),
):
    req = FlightSearchRequest(
        origin=origin.upper(), destination=destination.upper(),
        departure_date=departure_date, cabin_class=cabin_class,
        adults=adults, children=children, sort_by=sort_by, sort_order=sort_order,
    )
    return await _service.search(req)
