from fastapi import APIRouter, Depends, Query
from ..schemas.notification import SendNotificationRequest, NotificationResponse
from ..services.notification_service import NotificationService
from ..dependencies import get_notification_service, get_current_user_id, require_admin

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.post("/send", response_model=NotificationResponse, status_code=201)
async def send_notification(
    req: SendNotificationRequest,
    service: NotificationService = Depends(get_notification_service),
):
    """Send a notification (internal use by other microservices)."""
    return await service.send(req)


@router.get("/my", response_model=list[NotificationResponse])
async def get_my_notifications(
    unread_only: bool = Query(default=False),
    user_id: int = Depends(get_current_user_id),
    service: NotificationService = Depends(get_notification_service),
):
    """Get all notifications for the authenticated user."""
    return await service.get_user_notifications(user_id, unread_only)


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_read(
    notification_id: int,
    user_id: int = Depends(get_current_user_id),
    service: NotificationService = Depends(get_notification_service),
):
    """Mark a notification as read."""
    return await service.mark_read(notification_id, user_id)


@router.get("/booking/{booking_id}", response_model=list[NotificationResponse])
async def get_booking_notifications(
    booking_id: int,
    user_id: int = Depends(get_current_user_id),
    service: NotificationService = Depends(get_notification_service),
):
    """Get all notifications related to a specific booking."""
    return await service.get_booking_notifications(booking_id)


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification(
    notification_id: int,
    user_id: int = Depends(get_current_user_id),
    service: NotificationService = Depends(get_notification_service),
):
    """Get a specific notification by ID."""
    return await service.get_by_id(notification_id)


@router.get("/", response_model=list[NotificationResponse])
async def list_all_notifications(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, le=500),
    _: str = Depends(require_admin),
    service: NotificationService = Depends(get_notification_service),
):
    """List all notifications (admin only)."""
    return await service.get_all(skip, limit)
