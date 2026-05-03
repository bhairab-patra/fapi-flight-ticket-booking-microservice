import httpx
from .config import settings

async def fetch_flights(origin: str, destination: str, departure_date: str) -> list[dict]:
    url = f"{settings.flight_service_url}/api/flights/search"
    params = {"origin": origin, "destination": destination, "departure_date": departure_date}
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        return resp.json()
