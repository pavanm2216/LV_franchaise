from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from models.franchise_licence import FranchiseLicence
from repositories.franchise_licence import find_licence_for_update, save_licence_status
from schemas.company import LicenceVerificationUpdate


class LicenceNotFound(Exception):
    pass


class LicenceVerificationConflict(Exception):
    pass


async def change_licence_verification(
    session: AsyncSession,
    licence_id: UUID,
    update: LicenceVerificationUpdate,
) -> tuple[FranchiseLicence, str]:
    async with session.begin():
        record = await find_licence_for_update(session, licence_id)
        if record is None:
            raise LicenceNotFound

        franchise, index, licence, expired = record
        if update.verificationStatus == "Verified":
            if not (licence.registration_number or "").strip() or licence.expiry_date is None:
                raise LicenceVerificationConflict(
                    "A registration number and expiry date are required."
                )
            if expired:
                raise LicenceVerificationConflict("An expired licence cannot be verified.")
        elif expired or licence.verification_status in ("Missing", "Expired"):
            raise LicenceVerificationConflict(
                "A missing or expired licence cannot be marked unverified."
            )

        save_licence_status(franchise, index, update.verificationStatus)
        licence.verification_status = update.verificationStatus
        franchisee_name = franchise.name

    return licence, franchisee_name
