import uuid
from decimal import Decimal
from fastapi import HTTPException
import httpx

from ..config import settings
from ..models.payment import Payment, PaymentStatus
from ..repositories.payment_repository import PaymentRepository
from ..schemas.payment import PaymentCreateRequest


class PaymentService:
    def __init__(self, repo: PaymentRepository):
        self.repo = repo

    async def _notify_booking_confirmed(self, booking_id: int, payment_id: int) -> None:
        """Notify booking service that payment succeeded."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                await client.post(
                    f"{settings.booking_service_url}/api/bookings/{booking_id}/confirm",
                    params={"payment_id": payment_id},
                    headers={"X-Auth-Role": "ADMIN"},
                )
        except Exception:
            pass  # Non-critical; booking confirmation can be retried

    async def create_payment(self, user_id: int, req: PaymentCreateRequest) -> Payment:
        # Simulate payment gateway call
        transaction_id = str(uuid.uuid4()).replace("-", "").upper()[:20]

        # In a real system: call actual payment gateway here
        # For demonstration, all payments succeed
        payment = Payment(
            booking_id=req.booking_id,
            user_id=user_id,
            amount=req.amount,
            currency=req.currency,
            method=req.method,
            status=PaymentStatus.PROCESSING,
            transaction_id=transaction_id,
            gateway_response="SIMULATED_SUCCESS",
        )
        payment = await self.repo.create(payment)

        # Mark as success
        payment.status = PaymentStatus.SUCCESS
        payment = await self.repo.update(payment)

        # Notify booking service
        await self._notify_booking_confirmed(req.booking_id, payment.id)

        return payment

    async def get_by_id(self, payment_id: int) -> Payment:
        p = await self.repo.get_by_id(payment_id)
        if not p:
            raise HTTPException(status_code=404, detail="Payment not found")
        return p

    async def get_by_booking(self, booking_id: int) -> list[Payment]:
        return await self.repo.get_by_booking_id(booking_id)

    async def get_user_payments(self, user_id: int) -> list[Payment]:
        return await self.repo.get_by_user_id(user_id)

    async def get_all(self, skip: int = 0, limit: int = 50) -> list[Payment]:
        return await self.repo.get_all(skip, limit)

    async def refund(self, payment_id: int, amount: Decimal | None, user_id: int) -> Payment:
        payment = await self.get_by_id(payment_id)
        if payment.user_id != user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        if payment.status != PaymentStatus.SUCCESS:
            raise HTTPException(status_code=400, detail="Only successful payments can be refunded")

        refund_amount = amount if amount is not None else payment.amount

        if refund_amount > payment.amount:
            raise HTTPException(status_code=400, detail="Refund amount exceeds payment amount")

        payment.refunded_amount = refund_amount
        if refund_amount == payment.amount:
            payment.status = PaymentStatus.REFUNDED
        else:
            payment.status = PaymentStatus.PARTIALLY_REFUNDED

        return await self.repo.update(payment)
