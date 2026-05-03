from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..database import Base

class Route(Base):
    __tablename__ = "routes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    origin_airport_id: Mapped[int] = mapped_column(ForeignKey("airports.id"), nullable=False)
    destination_airport_id: Mapped[int] = mapped_column(ForeignKey("airports.id"), nullable=False)
    distance_km: Mapped[int | None] = mapped_column(Integer, nullable=True)
    typical_duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
