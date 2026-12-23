from uuid import UUID

from sqlalchemy import Text, Uuid, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class Product(Base):
    __tablename__ = "PRODUCTS"
    __table_args__ = {"schema": "public"}

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(Text)
    partner_name: Mapped[str] = mapped_column(Text)
    eligibility_rules: Mapped[str | None] = mapped_column(Text)
    rate_card_summary: Mapped[str | None] = mapped_column(Text)
    availability_status: Mapped[str] = mapped_column(
        Text, server_default="Inactive"
    )
    commission_basis: Mapped[str | None] = mapped_column(Text)

    required_documents: Mapped[list[str]] = mapped_column(
        ARRAY(Text), server_default=text("ARRAY[]::text[]")
    )
