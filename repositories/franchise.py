from uuid import UUID

from sqlalchemy import case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, undefer

from models.franchise import Franchise, FranchiseTier


async def list_franchises(
    session: AsyncSession,
    search: str = "",
    tier: str | None = None,
) -> list[Franchise]:
    statement = (
        select(Franchise)
        .options(joinedload(Franchise.tier))
        .order_by(Franchise.franchisee_code)
    )

    search_text = search.strip()
    if search_text:
        statement = statement.where(
            or_(
                Franchise.franchisee_code.icontains(search_text, autoescape=True),
                Franchise.name.icontains(search_text, autoescape=True),
                Franchise.business_name.icontains(search_text, autoescape=True),
                Franchise.city.icontains(search_text, autoescape=True),
            )
        )

    if tier is not None:
        statement = statement.where(Franchise.tier.has(FranchiseTier.name == tier))

    franchises = await session.scalars(statement)
    return list(franchises.all())

async def list_franchise_tiers(
    session: AsyncSession,
) -> list[FranchiseTier]:
    tier_order = case(
        {"Starter": 1, "Professional": 2, "Premier": 3},
        value=FranchiseTier.name,
        else_=4,
    )
    statement = (
        select(FranchiseTier)
        .options(undefer(FranchiseTier.allowed_categories))
        .order_by(tier_order, FranchiseTier.name)
    )

    return list((await session.scalars(statement)).all())

async def find_tier_by_name(
    session: AsyncSession,
    name: str,
) -> FranchiseTier | None:
    statement = select(FranchiseTier).where(FranchiseTier.name == name)
    return await session.scalar(statement)


async def insert_franchise(
    session: AsyncSession,
    franchise: Franchise,
) -> None:
    session.add(franchise)
    await session.flush()


async def find_franchise(
    session: AsyncSession,
    franchise_id: UUID,
) -> Franchise | None:
    return await session.get(Franchise, franchise_id)