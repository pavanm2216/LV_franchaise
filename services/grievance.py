import os
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from models.service_ticket import ServiceTicket, TicketResponse
from repositories.grievance import find_grievance_for_update, is_active_company_user
from schemas.company import GrievanceResponseCreate


class GrievanceNotFound(Exception):
    pass


class GrievanceActorNotConfigured(Exception):
    pass


async def record_grievance_response(
    session: AsyncSession,
    grievance_id: UUID,
    data: GrievanceResponseCreate,
) -> ServiceTicket:
    async with session.begin():
        ticket = await find_grievance_for_update(session, grievance_id)
        if ticket is None:
            raise GrievanceNotFound

        try:
            actor_id = UUID(os.getenv("DEMO_COMPANY_USER_ID", ""))
        except ValueError as exc:
            raise GrievanceActorNotConfigured from exc

        if not await is_active_company_user(session, actor_id):
            raise GrievanceActorNotConfigured

        ticket.responses.append(
            TicketResponse(
                id=uuid4(),
                actor_user_id=actor_id,
                actor_role="COMPANY",
                message=data.message,
            )
        )
        if data.status is not None:
            ticket.status = data.status

        await session.flush()

    return ticket
