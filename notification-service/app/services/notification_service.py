from datetime import datetime, timezone
from fastapi import HTTPException
from ..models.notification import Notification, NotificationChannel, NotificationStatus
from ..repositories.notification_repository import NotificationRepository
from ..schemas.notification import SendNotificationRequest
from .email_service import EmailService


class NotificationService:
    def __init__(self, repo: NotificationRepository):
        self.repo = repo
        self.email_service = EmailService()

    async def send(self, req: SendNotificationRequest) -> Notification:
        notification = Notification(
            user_id=req.user_id,
            booking_id=req.booking_id,
            notification_type=req.notification_type,
            channel=req.channel,
            recipient_email=req.recipient_email,
            recipient_phone=req.recipient_phone,
            subject=req.subject,
            body=req.body,
            status=NotificationStatus.PENDING,
        )
        notification = await self.repo.create(notification)

        # Attempt delivery
        success = False
        if req.channel == NotificationChannel.EMAIL and req.recipient_email:
            success = await self.email_service.send(req.recipient_email, req.subject, req.body)
        elif req.channel == NotificationChannel.IN_APP:
            # In-app notifications are stored only — no external delivery needed
            success = True
        else:
            # SMS/Push: not implemented, mark as skipped
            notification.status = NotificationStatus.SKIPPED
            return await self.repo.update(notification)

        if success:
            notification.status = NotificationStatus.SENT
            notification.sent_at = datetime.now(timezone.utc)
        else:
            notification.status = NotificationStatus.FAILED
            notification.error_message = "Delivery failed"

        return await self.repo.update(notification)

    async def get_by_id(self, notification_id: int) -> Notification:
        n = await self.repo.get_by_id(notification_id)
        if not n:
            raise HTTPException(status_code=404, detail="Notification not found")
        return n

    async def get_user_notifications(self, user_id: int, unread_only: bool = False) -> list[Notification]:
        return await self.repo.get_by_user_id(user_id, unread_only)

    async def get_booking_notifications(self, booking_id: int) -> list[Notification]:
        return await self.repo.get_by_booking_id(booking_id)

    async def mark_read(self, notification_id: int, user_id: int) -> Notification:
        n = await self.get_by_id(notification_id)
        if n.user_id != user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        n.is_read = True
        return await self.repo.update(n)

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Notification]:
        return await self.repo.get_all(skip, limit)
