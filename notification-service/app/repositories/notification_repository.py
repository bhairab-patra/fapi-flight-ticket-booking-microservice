from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.notification import Notification, NotificationStatus


class NotificationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, notification_id: int) -> Notification | None:
        result = await self.db.execute(select(Notification).where(Notification.id == notification_id))
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: int, unread_only: bool = False) -> list[Notification]:
        query = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            query = query.where(Notification.is_read == False)
        query = query.order_by(Notification.created_at.desc())
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_by_booking_id(self, booking_id: int) -> list[Notification]:
        result = await self.db.execute(
            select(Notification)
            .where(Notification.booking_id == booking_id)
            .order_by(Notification.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_pending(self) -> list[Notification]:
        result = await self.db.execute(
            select(Notification).where(Notification.status == NotificationStatus.PENDING)
        )
        return list(result.scalars().all())

    async def create(self, notification: Notification) -> Notification:
        self.db.add(notification)
        await self.db.commit()
        await self.db.refresh(notification)
        return notification

    async def update(self, notification: Notification) -> Notification:
        await self.db.commit()
        await self.db.refresh(notification)
        return notification

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Notification]:
        result = await self.db.execute(
            select(Notification).order_by(Notification.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
