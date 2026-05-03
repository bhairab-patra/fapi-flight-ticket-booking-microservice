from datetime import datetime
from pydantic import BaseModel, EmailStr
from ..models.notification import NotificationType, NotificationStatus, NotificationChannel


class SendNotificationRequest(BaseModel):
    user_id: int
    booking_id: int | None = None
    notification_type: NotificationType
    channel: NotificationChannel = NotificationChannel.EMAIL
    recipient_email: str | None = None
    recipient_phone: str | None = None
    subject: str
    body: str


class NotificationCreateRequest(BaseModel):
    user_id: int
    booking_id: int | None = None
    notification_type: NotificationType
    channel: NotificationChannel = NotificationChannel.EMAIL
    recipient_email: str | None = None
    subject: str
    body: str


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    booking_id: int | None
    notification_type: NotificationType
    channel: NotificationChannel
    recipient_email: str | None
    subject: str
    body: str
    status: NotificationStatus
    error_message: str | None
    is_read: bool
    sent_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}
