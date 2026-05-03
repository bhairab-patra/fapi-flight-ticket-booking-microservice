from fastapi import APIRouter, Depends, Path, Query
from ..schemas.booking import BookingCreateRequest, BookingResponse, BookingDetailResponse, BookingCancelRequest
from ..services.booking_service import BookingService
from ..dependencies import get_booking_service, get_current_user_id, require_admin

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


@router.post("/", response_model=BookingDetailResponse, status_code=201)
async def create_booking(
    req: BookingCreateRequest,
    user_id: int = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    """Create a new flight booking."""
    return await service.create(user_id, req)


@router.get("/my", response_model=list[BookingDetailResponse])
async def get_my_bookings(
    user_id: int = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    """Get all bookings for the authenticated user."""
    return await service.get_user_bookings(user_id)


@router.get("/reference/{reference}", response_model=BookingDetailResponse)
async def get_by_reference(
    reference: str,
    service: BookingService = Depends(get_booking_service),
):
    """Look up a booking by its reference code."""
    return await service.get_by_reference(reference)


@router.get("/{booking_id}", response_model=BookingDetailResponse)
async def get_booking(
    booking_id: int,
    user_id: int = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    """Get a specific booking by ID (must belong to authenticated user)."""
    booking = await service.get_by_id(booking_id)
    return booking


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
async def cancel_booking(
    booking_id: int,
    req: BookingCancelRequest,
    user_id: int = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    """Cancel a booking."""
    return await service.cancel(booking_id, user_id)


@router.post("/{booking_id}/confirm", response_model=BookingResponse)
async def confirm_booking(
    booking_id: int,
    payment_id: int = Query(...),
    _: str = Depends(require_admin),
    service: BookingService = Depends(get_booking_service),
):
    """Confirm a booking after payment (admin/internal use)."""
    return await service.confirm(booking_id, payment_id)


@router.get("/", response_model=list[BookingDetailResponse])
async def list_all_bookings(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, le=200),
    _: str = Depends(require_admin),
    service: BookingService = Depends(get_booking_service),
):
    """List all bookings (admin only)."""
    return await service.get_all(skip, limit)
