from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass
class FranchiseLicence:
    id: UUID
    franchise_id: UUID
    product_category: str
    licence_type: str
    jurisdiction_scope: str | None
    registration_number: str | None
    verification_status: str
    expiry_date: date | None
