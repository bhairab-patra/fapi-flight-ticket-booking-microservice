from fastapi import Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from .database import get_db
from .repositories.booking_repository import BookingRepository
from .services.booking_service import BookingService


async def get_booking_service(db: AsyncSession = Depends(get_db)) -> BookingService:
    return BookingService(BookingRepository(db))


async def get_current_user_id(x_auth_user_id: str = Header(...)) -> int:
    try:
        return int(x_auth_user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid user context")


async def require_admin(x_auth_role: str = Header(default="USER")) -> str:
    if x_auth_role != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin access required")
    return x_auth_role
