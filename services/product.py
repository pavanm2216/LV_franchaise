from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from models.product import Product
from repositories.product import find_product, insert_product
from schemas.company import ProductAvailabilityUpdate, ProductCreate


class ProductNotFound(Exception):
    pass


async def create_catalogue_product(
    session: AsyncSession,
    data: ProductCreate,
) -> Product:
    product = Product(
        id=uuid4(),
        name=data.name,
        category=data.category,
        partner_name=data.partnerName,
        eligibility_rules=data.eligibilityRules,
        rate_card_summary=data.rateCardSummary,
        availability_status="Inactive",
        required_documents=[],
    )

    async with session.begin():
        await insert_product(session, product)

    return product


async def change_product_availability(
    session: AsyncSession,
    product_id: UUID,
    update: ProductAvailabilityUpdate,
) -> Product:
    async with session.begin():
        product = await find_product(session, product_id)
        if product is None:
            raise ProductNotFound

        product.availability_status = update.availabilityStatus

    return product