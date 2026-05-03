import enum
from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, ForeignKey, DateTime, Numeric, Enum, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column
from ..database import Base
from .flight import CabinClass

class SeatStatus(str, enum.Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    BOOKED = "BOOKED"
    BLOCKED = "BLOCKED"

class FlightSeat(Base):
    __tablename__ = "flight_seats"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    flight_id: Mapped[int] = mapped_column(ForeignKey("flights.id"), nullable=False, index=True)
    seat_number: Mapped[str] = mapped_column(String(5), nullable=False)
    cabin_class: Mapped[CabinClass] = mapped_column(Enum(CabinClass), nullable=False)
    status: Mapped[SeatStatus] = mapped_column(Enum(SeatStatus), default=SeatStatus.AVAILABLE)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    is_window: Mapped[bool] = mapped_column(Boolean, default=False)
    is_aisle: Mapped[bool] = mapped_column(Boolean, default=False)
    is_extra_legroom: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
