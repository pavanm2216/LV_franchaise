from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Numeric, SmallInteger, Text, Uuid, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


class FranchiseTier(Base):
    __tablename__ = "FRANCHISE_TIERS"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    name: Mapped[str] = mapped_column(Text, unique=True)
    intended_for: Mapped[str | None] = mapped_column(Text)
    franchise_fee: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    monthly_platform_fee: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    allowed_categories: Mapped[list[str]] = mapped_column(
        ARRAY(Text), server_default=text("ARRAY[]::text[]"), deferred=True
    )

class Franchise(Base):
    __tablename__ = "FRANCHISES"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    franchisee_code: Mapped[str] = mapped_column(Text, unique=True)
    name: Mapped[str] = mapped_column(Text)
    business_name: Mapped[str] = mapped_column(Text)
    city: Mapped[str] = mapped_column(Text)
    region: Mapped[str | None] = mapped_column(Text)

    agreements: Mapped[list[dict]] = mapped_column(
        JSONB, server_default=text("'[]'::jsonb"), deferred=True
    )
    licences: Mapped[list[dict]] = mapped_column(
        JSONB, server_default=text("'[]'::jsonb"), deferred=True
    )

    tier_id: Mapped[UUID] = mapped_column(
        ForeignKey("public.FRANCHISE_TIERS.id")
    )
    tier: Mapped[FranchiseTier] = relationship(lazy="raise")

    onboarding_step: Mapped[int] = mapped_column(
        SmallInteger, server_default=text("1")
    )
    onboarding_status: Mapped[str] = mapped_column(Text, server_default="Applied")
    eligibility_status: Mapped[str] = mapped_column(Text, server_default="Pending")
    kyc_kyb_status: Mapped[str] = mapped_column(Text, server_default="Pending")
    business_verification_status: Mapped[str] = mapped_column(
        Text, server_default="Pending"
    )
    certification_status: Mapped[str] = mapped_column(Text, server_default="Pending")
    platform_activation_status: Mapped[str] = mapped_column(
        Text, server_default="Inactive"
    )

    relationship_manager_user_id: Mapped[UUID | None] = mapped_column(Uuid)
    bank_account_masked: Mapped[str | None] = mapped_column(Text)
    bank_verified: Mapped[bool] = mapped_column(server_default=text("false"))
    vc_approved_user: Mapped[bool] = mapped_column(server_default=text("false"))

    suspension_status: Mapped[str] = mapped_column(Text, server_default="None")
    suspension_reason: Mapped[str | None] = mapped_column(Text)
    exit_status: Mapped[str] = mapped_column(Text, server_default="Active")
    customer_reassignment_target: Mapped[str | None] = mapped_column(Text)
    final_settlement_status: Mapped[str | None] = mapped_column(Text)
    clawback_adjustment_note: Mapped[str | None] = mapped_column(Text)
    joined_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
