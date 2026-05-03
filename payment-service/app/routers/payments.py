from fastapi import APIRouter, Depends, Query
from ..schemas.payment import PaymentCreateRequest, PaymentResponse, PaymentRefundRequest
from ..services.payment_service import PaymentService
from ..dependencies import get_payment_service, get_current_user_id, require_admin

router = APIRouter(prefix="/api/payments", tags=["Payments"])


@router.post("/", response_model=PaymentResponse, status_code=201)
async def create_payment(
    req: PaymentCreateRequest,
    user_id: int = Depends(get_current_user_id),
    service: PaymentService = Depends(get_payment_service),
):
    """Process a payment for a booking."""
    return await service.create_payment(user_id, req)


@router.get("/my", response_model=list[PaymentResponse])
async def get_my_payments(
    user_id: int = Depends(get_current_user_id),
    service: PaymentService = Depends(get_payment_service),
):
    """Get all payments for the authenticated user."""
    return await service.get_user_payments(user_id)


@router.get("/booking/{booking_id}", response_model=list[PaymentResponse])
async def get_booking_payments(
    booking_id: int,
    user_id: int = Depends(get_current_user_id),
    service: PaymentService = Depends(get_payment_service),
):
    """Get all payments for a specific booking."""
    return await service.get_by_booking(booking_id)


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: int,
    user_id: int = Depends(get_current_user_id),
    service: PaymentService = Depends(get_payment_service),
):
    """Get a specific payment by ID."""
    return await service.get_by_id(payment_id)


@router.post("/{payment_id}/refund", response_model=PaymentResponse)
async def refund_payment(
    payment_id: int,
    req: PaymentRefundRequest,
    user_id: int = Depends(get_current_user_id),
    service: PaymentService = Depends(get_payment_service),
):
    """Request a refund for a payment."""
    return await service.refund(payment_id, req.amount, user_id)


@router.get("/", response_model=list[PaymentResponse])
async def list_all_payments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, le=200),
    _: str = Depends(require_admin),
    service: PaymentService = Depends(get_payment_service),
):
    """List all payments (admin only)."""
    return await service.get_all(skip, limit)
