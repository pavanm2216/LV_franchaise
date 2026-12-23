from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from models.franchise import Franchise
from repositories.franchise import find_tier_by_name, insert_franchise
from schemas.company import FranchiseApplicationCreate
from uuid import UUID, uuid4

from repositories.franchise import (
    find_franchise,
    find_tier_by_name,
    insert_franchise,
)

class FranchiseTierNotConfigured(Exception):
    pass


async def create_franchise(
    session: AsyncSession,
    application: FranchiseApplicationCreate,
) -> Franchise:
    async with session.begin():
        tier = await find_tier_by_name(session, application.tier)
        if tier is None:
            raise FranchiseTierNotConfigured(application.tier)

        franchise_id = uuid4()
        franchise = Franchise(
            id=franchise_id,
            franchisee_code=f"FR-{franchise_id.hex.upper()}",
            name=application.name,
            business_name=application.businessName,
            city=application.city,
            region=application.region,
            tier=tier,
        )

        await insert_franchise(session, franchise)

    return franchise

class FranchiseNotFound(Exception):
    pass


async def change_franchise_tier(
    session: AsyncSession,
    franchise_id: UUID,
    tier_name: str,
) -> Franchise:
    async with session.begin():
        franchise = await find_franchise(session, franchise_id)
        if franchise is None:
            raise FranchiseNotFound

        tier = await find_tier_by_name(session, tier_name)
        if tier is None:
            raise FranchiseTierNotConfigured(tier_name)

        franchise.tier = tier
        await session.flush()

    return franchise