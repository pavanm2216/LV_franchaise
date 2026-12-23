from datetime import date
from uuid import UUID

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import undefer

from models.franchise import Franchise
from models.franchise_licence import FranchiseLicence


async def list_franchise_licences(
    session: AsyncSession,
    status: str | None = None,
) -> list[tuple[FranchiseLicence, str, str]]:
    result = await session.execute(text("""
        WITH licences AS (
            SELECT l.*, f.id AS franchise_id, f.name AS franchisee_name,
                CASE WHEN l.verification_status <> 'Missing' AND l.expiry_date < CURRENT_DATE
                     THEN 'Expired' ELSE l.verification_status END AS effective_status
            FROM public."FRANCHISES" AS f
            CROSS JOIN LATERAL jsonb_to_recordset(f.licences) AS l(
                id uuid, product_category text, licence_type text, jurisdiction_scope text,
                registration_number text, verification_status text, expiry_date date
            )
        )
        SELECT * FROM licences
        WHERE CAST(:status AS text) IS NULL OR effective_status = :status
        ORDER BY franchisee_name, product_category, id
    """), {"status": status})
    licences = []
    for record in result.mappings():
        row = dict(record)
        name = row.pop("franchisee_name")
        effective_status = row.pop("effective_status")
        licences.append((FranchiseLicence(**row), name, effective_status))
    return licences


async def find_licence_for_update(
    session: AsyncSession,
    licence_id: UUID,
) -> tuple[Franchise, int, FranchiseLicence, bool] | None:
    licence_key = str(licence_id)
    statement = (
        select(Franchise, func.current_date())
        .where(Franchise.licences.contains([{"id": licence_key}]))
        .options(undefer(Franchise.licences))
        .with_for_update(of=Franchise)
    )
    row = (await session.execute(statement)).one_or_none()
    if row is None:
        return None

    franchise, database_date = row
    for index, data in enumerate(franchise.licences):
        if data["id"] == licence_key:
            expiry_date = date.fromisoformat(data["expiry_date"]) if data.get("expiry_date") else None
            licence = FranchiseLicence(
                id=licence_id,
                franchise_id=franchise.id,
                product_category=data["product_category"],
                licence_type=data["licence_type"],
                jurisdiction_scope=data.get("jurisdiction_scope"),
                registration_number=data.get("registration_number"),
                verification_status=data["verification_status"],
                expiry_date=expiry_date,
            )
            expired = expiry_date is not None and expiry_date < database_date
            return franchise, index, licence, expired
    return None


def save_licence_status(franchise: Franchise, index: int, status: str) -> None:
    licences = list(franchise.licences)
    licences[index] = {**licences[index], "verification_status": status}
    franchise.licences = licences
