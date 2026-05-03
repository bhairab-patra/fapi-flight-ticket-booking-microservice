from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from ..models.booking import Booking, BookingStatus


class BookingRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, booking_id: int) -> Booking | None:
        result = await self.db.execute(
            select(Booking)
            .options(selectinload(Booking.passengers))
            .where(Booking.id == booking_id)
        )
        return result.scalar_one_or_none()

    async def get_by_reference(self, reference: str) -> Booking | None:
        result = await self.db.execute(
            select(Booking)
            .options(selectinload(Booking.passengers))
            .where(Booking.booking_reference == reference)
        )
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: int) -> list[Booking]:
        result = await self.db.execute(
            select(Booking)
            .options(selectinload(Booking.passengers))
            .where(Booking.user_id == user_id)
            .order_by(Booking.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_all(self, skip: int = 0, limit: int = 50) -> list[Booking]:
        result = await self.db.execute(
            select(Booking)
            .options(selectinload(Booking.passengers))
            .order_by(Booking.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, booking: Booking) -> Booking:
        self.db.add(booking)
        await self.db.commit()
        result = await self.db.execute(
            select(Booking)
            .options(selectinload(Booking.passengers))
            .where(Booking.id == booking.id)
        )
        return result.scalar_one()

    async def update(self, booking: Booking) -> Booking:
        await self.db.commit()
        result = await self.db.execute(
            select(Booking)
            .options(selectinload(Booking.passengers))
            .where(Booking.id == booking.id)
        )
        return result.scalar_one()
