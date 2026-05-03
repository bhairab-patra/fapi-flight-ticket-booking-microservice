from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel
from ..models.payment import PaymentStatus, PaymentMethod


class PaymentCreateRequest(BaseModel):
    booking_id: int
    amount: Decimal
    currency: str = "USD"
    method: PaymentMethod
    card_last_four: str | None = None
    card_holder_name: str | None = None


class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    user_id: int
    amount: Decimal
    currency: str
    method: PaymentMethod
    status: PaymentStatus
    transaction_id: str | None
    gateway_response: str | None
    refunded_amount: Decimal | None
    failure_reason: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class PaymentRefundRequest(BaseModel):
    amount: Decimal | None = None
    reason: str | None = None
