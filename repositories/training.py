from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.franchise import Franchise
from models.training import TrainingModule, TrainingProgress


async def list_training_modules(session: AsyncSession) -> list[TrainingModule]:
    statement = select(TrainingModule).order_by(TrainingModule.title, TrainingModule.id)
    return list((await session.scalars(statement)).all())


async def list_training_progress(
    session: AsyncSession,
) -> list[tuple[TrainingProgress, str, str]]:
    statement = (
        select(TrainingProgress, TrainingModule.title, Franchise.name)
        .join(TrainingModule, TrainingModule.id == TrainingProgress.training_module_id)
        .join(Franchise, Franchise.id == TrainingProgress.franchise_id)
        .order_by(Franchise.name, TrainingModule.title, TrainingProgress.id)
    )
    result = await session.execute(statement)
    return [(progress, title, name) for progress, title, name in result]
