from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from models.marketing import MarketingAsset
from repositories.marketing import find_marketing_asset, insert_marketing_asset
from schemas.company import MarketingApprovalUpdate, MarketingItemCreate


class MarketingAssetNotFound(Exception):
    pass


async def create_marketing_asset(
    session: AsyncSession,
    data: MarketingItemCreate,
) -> MarketingAsset:
    asset = MarketingAsset(
        id=uuid4(),
        title=data.title,
        type=data.type,
        summary=data.summary,
        approval_status="Pending Company Approval",
    )
    async with session.begin():
        await insert_marketing_asset(session, asset)

    return asset


async def change_marketing_approval(
    session: AsyncSession,
    asset_id: UUID,
    update: MarketingApprovalUpdate,
) -> MarketingAsset:
    async with session.begin():
        asset = await find_marketing_asset(session, asset_id)
        if asset is None:
            raise MarketingAssetNotFound

        if asset.approval_status != update.approvalStatus:
            asset.approval_status = update.approvalStatus
            # Attribution will come from the signed-in approver when auth is added.
            asset.approved_by_user_id = None

    return asset
