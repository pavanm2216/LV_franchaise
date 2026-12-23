from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.product import Product


async def list_products(
    session: AsyncSession,
    category: str | None = None,
) -> list[Product]:
    statement = (
        select(Product)
        .order_by(Product.name, Product.id)
    )

    if category is not None:
        statement = statement.where(Product.category == category)

    return list((await session.scalars(statement)).all())


async def find_product(
    session: AsyncSession,
    product_id: UUID,
) -> Product | None:
    return await session.get(Product, product_id)


async def insert_product(session: AsyncSession, product: Product) -> None:
    session.add(product)
    await session.flush()