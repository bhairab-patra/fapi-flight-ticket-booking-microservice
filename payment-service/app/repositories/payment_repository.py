from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.payment import Payment


class PaymentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, payment_id: int) -> Payment | None:
        result = await self.db.execute(select(Payment).where(Payment.id == payment_id))
        return result.scalar_one_or_none()

    async def get_by_booking_id(self, booking_id: int) -> list[Payment]:
        result = await self.db.execute(
            select(Payment).where(Payment.booking_id == booking_id).order_by(Payment.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_user_id(self, user_id: int) -> list[Payment]:
        result = await self.db.execute(
            select(Payment).where(Payment.user_id == user_id).order_by(Payment.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_transaction_id(self, transaction_id: str) -> Payment | None:
        result = await self.db.execute(select(Payment).where(Payment.transaction_id == transaction_id))
        return result.scalar_one_or_none()

    async def create(self, payment: Payment) -> Payment:
        self.db.add(payment)
        await self.db.commit()
        await self.db.refresh(payment)
        return payment

    async def update(self, payment: Payment) -> Payment:
        await self.db.commit()
        await self.db.refresh(payment)
        return payment

    async def get_all(self, skip: int = 0, limit: int = 50) -> list[Payment]:
        result = await self.db.execute(
            select(Payment).order_by(Payment.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
