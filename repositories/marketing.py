from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.marketing import MarketingAsset


async def list_marketing_assets(
    session: AsyncSession,
    approval_status: str | None = None,
) -> list[MarketingAsset]:
    statement = select(MarketingAsset).order_by(
        MarketingAsset.created_at.desc(), MarketingAsset.id
    )

    if approval_status is not None:
        statement = statement.where(MarketingAsset.approval_status == approval_status)

    return list((await session.scalars(statement)).all())


async def find_marketing_asset(
    session: AsyncSession,
    asset_id: UUID,
) -> MarketingAsset | None:
    statement = select(MarketingAsset).where(MarketingAsset.id == asset_id).with_for_update()
    return await session.scalar(statement)


async def insert_marketing_asset(session: AsyncSession, asset: MarketingAsset) -> None:
    session.add(asset)
    await session.flush()
