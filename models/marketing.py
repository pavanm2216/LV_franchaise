from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, Text, Uuid, func, text
from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class MarketingAsset(Base):
    __tablename__ = "MARKETING_ASSETS"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    type: Mapped[str] = mapped_column(Text)
    summary: Mapped[str] = mapped_column(Text)
    compliance_checked: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    approval_status: Mapped[str] = mapped_column(Text, server_default="Pending Company Approval")
    # The existing PostgreSQL foreign key is enforced by the database.
    approved_by_user_id: Mapped[UUID | None] = mapped_column(Uuid)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
