from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, Text, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class TrainingModule(Base):
    __tablename__ = "TRAINING_MODULES"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(Text)
    is_refresher: Mapped[bool] = mapped_column(server_default=text("false"))
    duration_minutes: Mapped[int | None] = mapped_column(Integer)
    pass_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))


class TrainingProgress(Base):
    __tablename__ = "TRAINING_PROGRESS"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    franchise_id: Mapped[UUID] = mapped_column(ForeignKey("public.FRANCHISES.id"))
    training_module_id: Mapped[UUID] = mapped_column(
        ForeignKey("public.TRAINING_MODULES.id")
    )
    completion_status: Mapped[str] = mapped_column(Text, server_default="Not Started")
    assessment_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    certificate_status: Mapped[str] = mapped_column(Text, server_default="Not Issued")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    certificate_expiry_date: Mapped[date | None] = mapped_column(Date)
