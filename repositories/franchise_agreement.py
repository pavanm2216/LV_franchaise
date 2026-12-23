from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from models.franchise_agreement import FranchiseAgreement


async def list_franchise_agreements(
    session: AsyncSession,
) -> list[tuple[FranchiseAgreement, str, str]]:
    result = await session.execute(text("""
        SELECT a.*, f.id AS franchise_id, f.franchisee_code, f.name AS franchisee_name
        FROM public."FRANCHISES" AS f
        CROSS JOIN LATERAL jsonb_to_recordset(f.agreements) AS a(
            id uuid, document_title text, digital_status text, signing_authority text,
            franchise_fee_status text, recurring_fee_status text, updated_at timestamptz
        )
        ORDER BY a.updated_at DESC, a.id
    """))
    agreements = []
    for record in result.mappings():
        row = dict(record)
        code = row.pop("franchisee_code")
        name = row.pop("franchisee_name")
        agreements.append((FranchiseAgreement(**row), code, name))
    return agreements
