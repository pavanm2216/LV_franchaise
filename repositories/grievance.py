from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.service_ticket import ServiceTicket


GRIEVANCE_TYPE = "Complaint / Grievance"


async def list_grievances(
    session: AsyncSession,
    status: str | None = None,
) -> list[ServiceTicket]:
    statement = (
        select(ServiceTicket)
        .where(ServiceTicket.ticket_type == GRIEVANCE_TYPE)
        .options(selectinload(ServiceTicket.responses))
        .order_by(ServiceTicket.created_at.desc(), ServiceTicket.id)
    )
    if status is not None:
        statement = statement.where(ServiceTicket.status == status)

    return list((await session.scalars(statement)).all())


async def find_grievance_for_update(
    session: AsyncSession,
    grievance_id: UUID,
) -> ServiceTicket | None:
    statement = (
        select(ServiceTicket)
        .where(ServiceTicket.id == grievance_id, ServiceTicket.ticket_type == GRIEVANCE_TYPE)
        .options(selectinload(ServiceTicket.responses))
        .with_for_update()
    )
    return await session.scalar(statement)


async def is_active_company_user(session: AsyncSession, actor_id: UUID) -> bool:
    result = await session.scalar(
        text("""
            SELECT EXISTS (
                SELECT 1 FROM public."USERS"
                WHERE id = CAST(:actor_id AS uuid)
                  AND role = 'COMPANY'
                  AND status = 'Active'
            )
        """),
        {"actor_id": actor_id},
    )
    return bool(result)
