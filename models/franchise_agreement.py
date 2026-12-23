from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class FranchiseAgreement:
    id: UUID
    franchise_id: UUID
    document_title: str
    signing_authority: str | None
    franchise_fee_status: str
    recurring_fee_status: str | None
    updated_at: datetime
