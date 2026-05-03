from decimal import Decimal
from fastapi import HTTPException
from .schemas import FlightSearchRequest, FlightSearchResult, SearchResponse
from .client import fetch_flights

CABIN_PRICE_MAP = {
    "ECONOMY": ("economy_price", "available_economy_seats"),
    "PREMIUM_ECONOMY": ("premium_economy_price", "available_economy_seats"),
    "BUSINESS": ("business_price", "available_business_seats"),
    "FIRST": ("first_class_price", "available_first_seats"),
}

class SearchService:
    async def search(self, req: FlightSearchRequest) -> SearchResponse:
        raw_flights = await fetch_flights(req.origin, req.destination, str(req.departure_date))

        if not raw_flights:
            return SearchResponse(
                results=[], total=0,
                origin=req.origin, destination=req.destination,
                departure_date=req.departure_date,
                cabin_class=req.cabin_class,
                passengers=req.adults + req.children,
            )

        price_key, seats_key = CABIN_PRICE_MAP.get(req.cabin_class, ("economy_price", "available_economy_seats"))
        total_passengers = req.adults + req.children

        results = []
        for f in raw_flights:
            price = f.get(price_key) or f.get("economy_price")
            available = f.get(seats_key, 0)
            if not price or available < total_passengers:
                continue

            price_decimal = Decimal(str(price))
            results.append(FlightSearchResult(
                flight_id=f["id"],
                flight_number=f["flight_number"],
                airline_id=f["airline_id"],
                departure_time=f["departure_time"],
                arrival_time=f["arrival_time"],
                duration_minutes=f["duration_minutes"],
                cabin_class=req.cabin_class,
                price_per_adult=price_decimal,
                total_price=price_decimal * total_passengers,
                available_seats=available,
                stops=0,
                status=f["status"],
            ))

        # Sort
        reverse = req.sort_order == "desc"
        if req.sort_by == "price":
            results.sort(key=lambda x: x.total_price, reverse=reverse)
        elif req.sort_by == "duration":
            results.sort(key=lambda x: x.duration_minutes, reverse=reverse)
        elif req.sort_by == "departure":
            results.sort(key=lambda x: x.departure_time, reverse=reverse)

        return SearchResponse(
            results=results,
            total=len(results),
            origin=req.origin,
            destination=req.destination,
            departure_date=req.departure_date,
            cabin_class=req.cabin_class,
            passengers=total_passengers,
        )
