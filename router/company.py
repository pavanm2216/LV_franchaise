from datetime import date, datetime, timezone
from typing import Annotated
from uuid import UUID, uuid4
from models.product import Product
from repositories.product import list_products as query_products
from services.product import (
    ProductNotFound,
    change_product_availability,
    create_catalogue_product,
)
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from database.session import get_db
from models.franchise import Franchise
from repositories.franchise import list_franchise_tiers as query_franchise_tiers
from repositories.franchise import list_franchises as query_franchises
from repositories.franchise_agreement import (
    list_franchise_agreements as query_franchise_agreements,
)
from services.franchise import (
    FranchiseNotFound,
    FranchiseTierNotConfigured,
    change_franchise_tier,
    create_franchise,
)
from models.service_ticket import ServiceTicket
from repositories.grievance import list_grievances as query_grievances
from services.grievance import (
    GrievanceActorNotConfigured,
    GrievanceNotFound,
    record_grievance_response,
)
from models.marketing import MarketingAsset
from repositories.marketing import list_marketing_assets as query_marketing_assets
from services.marketing import (
    MarketingAssetNotFound,
    change_marketing_approval,
    create_marketing_asset,
)
from models.franchise_licence import FranchiseLicence
from repositories.franchise_licence import (
    list_franchise_licences as query_franchise_licences,
)
from services.franchise_licence import (
    LicenceNotFound,
    LicenceVerificationConflict,
    change_licence_verification,
)
from repositories.training import list_training_modules, list_training_progress
from schemas.company import (
    CompanyOverviewResponse,
    FranchiseListItem,
    FranchiseApplicationCreate,
    FranchiseTierUpdate,
    FranchiseTier,
    FranchiseAgreementListItem,
    ProductCatalogueItem,
    ProductCategory,
    ProductCreate,
    ProductAvailabilityUpdate,
    FranchiseTierListItem,
    LicenceVerificationStatus,
    FranchiseLicenceListItem,
    LicenceVerificationUpdate,
    CommissionReconciliationStatus,
    CommissionListItem,
    CompanyTrainingResponse,
    FranchiseTrainingRecord,
    TrainingCourseListItem,
    GrievanceListItem,
    GrievanceStatus,
    GrievanceResponseCreate,
    MarketingItem,
    MarketingApprovalStatus,
    MarketingItemCreate,
    MarketingApprovalUpdate,
    ManagementReportResponse,
    ManagementReportName,
    CompanyAdminResponse,
    AuditLogItem,
    SessionTimeoutUpdate,
    MakerCheckerAssignmentUpdate,
    AdminOperatorAssignment,

)

router = APIRouter(prefix="/company")
DatabaseSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("/overview", response_model=CompanyOverviewResponse, tags=["Overview"])
def get_company_overview():
    return {
        "fr50Summary": {
            "franchiseCount": 4,
            "franchiseActivationCount": 2,
            "activeFranchiseRatioPct": 50,
            "totalSalesVolume": 27_695_000,
            "totalAum": 11_850_000,
            "totalLoanDisbursals": 6_500_000,
            "totalInsurancePremiums": 145_000,
            "franchiseeChurnCount": 1,
            "commissionByProduct": [
                {"category": "Mutual Funds", "amount": 27_750},
                {"category": "Loans", "amount": 48_750},
                {"category": "Insurance", "amount": 21_750},
                {"category": "Real Estate", "amount": 138_000},
                {"category": "Venture Capital Services", "amount": 0},
            ],
        },
        "governance": {
            "verifiedLicences": 7,
            "totalLicences": 11,
            "blockedLicences": 4,
            "pendingMarketingAssets": 1,
            "unresolvedGrievances": 1,
            "activeProducts": 5,
            "totalProducts": 5,
        },
        "openDecisions": [
            "Confirm who contracts with franchisees, receives manufacturer "
            "commission, and acts as legal principal for each product.",
            "Confirm operating jurisdictions and regulators for each product line.",
            "Confirm commission splits and franchise and platform fees.",
            "Confirm whether venture capital services will launch and through "
            "which fund vehicle.",
            "Confirm how trail and renewal income is handled after franchisee exit.",
            "Confirm ownership of customer data and jointly built technology.",
            "Confirm pilot regions, franchisee targets, and success criteria.",
        ],
    }

def to_franchise_response(franchise: Franchise) -> FranchiseListItem:
    return FranchiseListItem(
        id=str(franchise.id),
        franchiseeCode=franchise.franchisee_code,
        name=franchise.name,
        businessName=franchise.business_name,
        city=franchise.city,
        region=franchise.region,
        tier=franchise.tier.name,
        onboardingStep=franchise.onboarding_step,
        onboardingStatus=franchise.onboarding_status,
        eligibilityStatus=franchise.eligibility_status,
        kycKybStatus=franchise.kyc_kyb_status,
        businessVerificationStatus=franchise.business_verification_status,
        platformActivationStatus=franchise.platform_activation_status,
        certificationStatus=franchise.certification_status,
        suspensionStatus=franchise.suspension_status,
        suspensionReason=franchise.suspension_reason,
        exitStatus=franchise.exit_status,
        relationshipManager=None,
    )


@router.get(
    "/franchises",
    response_model=list[FranchiseListItem],
    tags=["Franchise Management"],
    summary="List Franchises",
)
async def list_franchises(
    session: DatabaseSession,
    search: str = "",
    tier: FranchiseTier | None = None,
):
    franchises = await query_franchises(session, search=search, tier=tier)

    return [to_franchise_response(franchise) for franchise in franchises]


@router.post(
    "/franchises",
    response_model=FranchiseListItem,
    status_code=201,
    tags=["Franchise Management"],
    summary="Create Franchise Application",
)
async def create_franchise_application(
    application: FranchiseApplicationCreate,
    session: DatabaseSession,
):
    try:
        franchise = await create_franchise(session, application)
    except FranchiseTierNotConfigured as exc:
        raise HTTPException(
            status_code=409,
            detail=f"The {application.tier} tier is not configured in PostgreSQL.",
        ) from exc

    return to_franchise_response(franchise)


@router.patch(
    "/franchises/{franchise_id}/manage",
    response_model=FranchiseListItem,
    tags=["Franchise Management"],
    summary="Update Franchise Tier",
)
async def update_franchise_tier(
    franchise_id: UUID,
    update: FranchiseTierUpdate,
    session: DatabaseSession,
):
    try:
        franchise = await change_franchise_tier(session, franchise_id, update.tier)
    except FranchiseNotFound as exc:
        raise HTTPException(status_code=404, detail="Franchise not found.") from exc
    except FranchiseTierNotConfigured as exc:
        raise HTTPException(
            status_code=409,
            detail=f"Seed the {update.tier} tier in PostgreSQL first.",
        ) from exc

    return to_franchise_response(franchise)


@router.get(
    "/agreements",
    response_model=list[FranchiseAgreementListItem],
    tags=["Franchise Agreements"],
    summary="List Franchise Agreements",
)
async def list_franchise_agreements(session: DatabaseSession):
    records = await query_franchise_agreements(session)

    return [
        FranchiseAgreementListItem(
            id=str(agreement.id),
            franchiseeId=str(agreement.franchise_id),
            franchiseeCode=franchisee_code,
            franchiseeName=franchisee_name,
            documentTitle=agreement.document_title,
            digitalStatus=agreement.digital_status,
            signingAuthority=agreement.signing_authority,
            franchiseFeeStatus=agreement.franchise_fee_status,
            recurringFeeStatus=agreement.recurring_fee_status,
            updatedAt=agreement.updated_at,
        )
        for agreement, franchisee_code, franchisee_name in records
    ]



def to_product_response(product: Product) -> ProductCatalogueItem:
    return ProductCatalogueItem(
        id=str(product.id),
        name=product.name,
        category=product.category,
        partnerName=product.partner_name,
        eligibilityRules=product.eligibility_rules,
        requiredDocuments=product.required_documents,
        rateCardSummary=product.rate_card_summary,
        availabilityStatus=product.availability_status,
        commissionBasis=product.commission_basis,
    )


@router.get(
    "/products",
    response_model=list[ProductCatalogueItem],
    tags=["Product Catalogue"],
    summary="List Products",
)
async def list_products(
    session: DatabaseSession,
    category: ProductCategory | None = None,
):
    products = await query_products(session, category)
    return [to_product_response(product) for product in products]


@router.post(
    "/products",
    response_model=ProductCatalogueItem,
    status_code=201,
    tags=["Product Catalogue"],
    summary="Add Product",
)
async def create_product(data: ProductCreate, session: DatabaseSession):
    product = await create_catalogue_product(session, data)
    return to_product_response(product)


@router.patch(
    "/products/{product_id}",
    response_model=ProductCatalogueItem,
    tags=["Product Catalogue"],
    summary="Update Product Availability",
)
async def update_product_availability(
    product_id: UUID,
    update: ProductAvailabilityUpdate,
    session: DatabaseSession,
):
    try:
        product = await change_product_availability(session, product_id, update)
    except ProductNotFound as exc:
        raise HTTPException(status_code=404, detail="Product not found.") from exc

    return to_product_response(product)


@router.get(
    "/tiers",
    response_model=list[FranchiseTierListItem],
    tags=["Franchise Tiers"],
    summary="List Franchise Tiers",
)
async def list_franchise_tiers(session: DatabaseSession):
    tiers = await query_franchise_tiers(session)

    return [
        FranchiseTierListItem(
            tier=tier.name,
            intendedFor=tier.intended_for,
            productsUnlocked=tier.allowed_categories,
            franchiseFee=tier.franchise_fee,
            monthlyPlatformFee=tier.monthly_platform_fee,
        )
        for tier in tiers
    ]

def to_licence_response(
    licence: FranchiseLicence,
    franchisee_name: str,
    status: LicenceVerificationStatus,
) -> FranchiseLicenceListItem:
    return FranchiseLicenceListItem(
        id=str(licence.id),
        franchiseeId=str(licence.franchise_id),
        franchiseeName=franchisee_name,
        productCategory=licence.product_category,
        licenceType=licence.licence_type,
        jurisdictionScope=licence.jurisdiction_scope,
        registrationNumber=licence.registration_number,
        expiryDate=licence.expiry_date,
        verificationStatus=status,
    )


@router.get(
    "/licences",
    response_model=list[FranchiseLicenceListItem],
    tags=["Compliance & Licences"],
    summary="List Franchise Licences",
)
async def list_franchise_licences(
    session: DatabaseSession,
    verificationStatus: LicenceVerificationStatus | None = None,
):
    rows = await query_franchise_licences(session, verificationStatus)
    return [
        to_licence_response(licence, name, status)
        for licence, name, status in rows
    ]


@router.patch(
    "/licences/{licence_id}",
    response_model=FranchiseLicenceListItem,
    tags=["Compliance & Licences"],
    summary="Update Licence Verification",
)
async def update_licence_verification(
    licence_id: UUID,
    update: LicenceVerificationUpdate,
    session: DatabaseSession,
):
    try:
        licence, name = await change_licence_verification(session, licence_id, update)
    except LicenceNotFound as exc:
        raise HTTPException(status_code=404, detail="Licence not found.") from exc
    except LicenceVerificationConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return to_licence_response(licence, name, update.verificationStatus)


DEMO_COMMISSIONS = [
    CommissionListItem(
        id="com-001",
        franchiseeId="fr-001",
        productCategory="Mutual Funds",
        grossCommissionAmount=27_750,
        reconciliationStatus="Reconciled",
        payoutStatus="Pending",
    ),
    CommissionListItem(
        id="com-002",
        franchiseeId="fr-002",
        productCategory="Loans",
        grossCommissionAmount=48_750,
        reconciliationStatus="Pending",
        payoutStatus="Pending",
    ),
]


@router.get(
    "/commissions",
    response_model=list[CommissionListItem],
    tags=["Commission Oversight"],
    summary="List Commission Records",
)
def list_commissions(
    reconciliationStatus: CommissionReconciliationStatus | None = None,
):
    if reconciliationStatus is None:
        return DEMO_COMMISSIONS

    return [
        commission
        for commission in DEMO_COMMISSIONS
        if commission.reconciliationStatus == reconciliationStatus
    ]

@router.get(
    "/training",
    response_model=CompanyTrainingResponse,
    tags=["Training & Certification"],
    summary="List Training and Certification Records",
)
async def list_company_training(session: DatabaseSession):
    modules = await list_training_modules(session)
    records = await list_training_progress(session)

    return CompanyTrainingResponse(
        trainingModules=[
            TrainingCourseListItem(
                id=str(module.id),
                title=module.title,
                category=module.category,
                isRefresher=module.is_refresher,
                duration=(
                    f"{module.duration_minutes} min"
                    if module.duration_minutes is not None
                    else None
                ),
                passScore=module.pass_score,
                owner="The Company",
                administrator="Lendrixventech",
            )
            for module in modules
        ],
        trainingProgress=[
            FranchiseTrainingRecord(
                id=str(progress.id),
                moduleId=str(progress.training_module_id),
                moduleTitle=title,
                franchiseeId=str(progress.franchise_id),
                franchiseeName=name,
                completionStatus=progress.completion_status,
                assessmentScore=progress.assessment_score,
                certificateStatus=progress.certificate_status,
                completedAt=progress.completed_at,
            )
            for progress, title, name in records
        ],
    )


def to_grievance_response(ticket: ServiceTicket) -> GrievanceListItem:
    return GrievanceListItem(
        id=str(ticket.id),
        franchiseeId=str(ticket.franchise_id),
        subject=ticket.subject,
        status=ticket.status,
        responses=[reply.message for reply in ticket.responses],
    )


@router.get(
    "/grievances",
    response_model=list[GrievanceListItem],
    tags=["Complaints & Grievances"],
    summary="List Complaints and Grievances",
)
async def list_grievances(
    session: DatabaseSession,
    status: GrievanceStatus | None = None,
):
    tickets = await query_grievances(session, status)
    return [to_grievance_response(ticket) for ticket in tickets]


@router.post(
    "/grievances/{grievance_id}/responses",
    response_model=GrievanceListItem,
    status_code=201,
    tags=["Complaints & Grievances"],
    summary="Respond to a Grievance",
)
async def respond_to_grievance(
    grievance_id: UUID,
    response: GrievanceResponseCreate,
    session: DatabaseSession,
):
    try:
        ticket = await record_grievance_response(session, grievance_id, response)
    except GrievanceNotFound as exc:
        raise HTTPException(status_code=404, detail="Grievance not found.") from exc
    except GrievanceActorNotConfigured as exc:
        raise HTTPException(
            status_code=503,
            detail="Set DEMO_COMPANY_USER_ID to an active Company user UUID.",
        ) from exc

    return to_grievance_response(ticket)


def to_marketing_response(asset: MarketingAsset) -> MarketingItem:
    return MarketingItem(
        id=str(asset.id),
        title=asset.title,
        type=asset.type,
        summary=asset.summary,
        approvalStatus=asset.approval_status,
    )


@router.get(
    "/marketing",
    response_model=list[MarketingItem],
    tags=["Marketing & Brand Control"],
    summary="List Marketing Items",
)
async def list_marketing_items(
    session: DatabaseSession,
    approvalStatus: MarketingApprovalStatus | None = None,
):
    assets = await query_marketing_assets(session, approvalStatus)
    return [to_marketing_response(asset) for asset in assets]


@router.post(
    "/marketing",
    response_model=MarketingItem,
    status_code=201,
    tags=["Marketing & Brand Control"],
    summary="Create Marketing Item",
)
async def create_marketing_item(item: MarketingItemCreate, session: DatabaseSession):
    asset = await create_marketing_asset(session, item)
    return to_marketing_response(asset)


@router.patch(
    "/marketing/{item_id}/approve",
    response_model=MarketingItem,
    tags=["Marketing & Brand Control"],
    summary="Approve or Reject a Marketing Item",
)
async def update_marketing_approval(
    item_id: UUID,
    update: MarketingApprovalUpdate,
    session: DatabaseSession,
):
    try:
        asset = await change_marketing_approval(session, item_id, update)
    except MarketingAssetNotFound as exc:
        raise HTTPException(status_code=404, detail="Marketing item not found.") from exc

    return to_marketing_response(asset)


@router.get(
    "/reports",
    response_model=ManagementReportResponse,
    tags=["Management Reports"],
    summary="Get a Management Report",
)
def get_management_report(report: ManagementReportName = "Franchise Network"):
    summary = get_company_overview()["fr50Summary"]

    metrics = {
        "Franchise Network": ("franchiseCount", "count"),
        "Sales": ("totalSalesVolume", "INR"),
        "AUM": ("totalAum", "INR"),
        "Loan Disbursals": ("totalLoanDisbursals", "INR"),
        "Insurance Premiums": ("totalInsurancePremiums", "INR"),
        "Franchisee Churn": ("franchiseeChurnCount", "count"),
    }

    if report == "Franchise Activation":
        rows = [
            {
                "label": "Activated Franchises",
                "value": summary["franchiseActivationCount"],
                "unit": "count",
            },
            {
                "label": "Activation Rate",
                "value": summary["activeFranchiseRatioPct"],
                "unit": "percent",
            },
        ]
    elif report == "Commission by Product":
        rows = [
            {
                "label": product["category"],
                "value": product["amount"],
                "unit": "INR",
            }
            for product in summary["commissionByProduct"]
        ]
    else:
        field, unit = metrics[report]
        rows = [{"label": report, "value": summary[field], "unit": unit}]

    return {"report": report, "rows": rows}

DEMO_ADMIN_SETTINGS = CompanyAdminResponse(
    sessionTimeoutMinutes=None,
    accessReviewStatus="Pending Review",
    operatorAssignments=[
        {
            "id": "op-001",
            "name": "Operations User 1",
            "canActAsMaker": True,
            "canActAsChecker": False,
        },
        {
            "id": "op-002",
            "name": "Operations User 2",
            "canActAsMaker": False,
            "canActAsChecker": True,
        },
    ],
)


@router.get(
    "/admin",
    response_model=CompanyAdminResponse,
    tags=["Administration & Audit"],
    summary="Get Administration Settings",
)
def get_company_admin_settings():
    return DEMO_ADMIN_SETTINGS

DEMO_AUDIT_LOGS = [
    AuditLogItem(
        id="audit-001",
        actorName="Company Account User",
        action="MARKETING_APPROVED",
        resourceId="mkt-002",
        timestamp="2026-12-04T10:30:00+05:30",
        description="Approved the demo brand guidelines.",
    ),
    AuditLogItem(
        id="audit-002",
        actorName="Operations User 1",
        action="FRANCHISE_APPLICATION_CREATED",
        resourceId="fr-003",
        timestamp="2026-12-04T09:15:00+05:30",
        description="Created a demo franchise application.",
    ),
]


@router.get(
    "/audit-logs",
    response_model=list[AuditLogItem],
    tags=["Administration & Audit"],
    summary="List Audit Logs",
)
def list_audit_logs(
    actor: str | None = None,
    action: str | None = None,
):
    actor_filter = (actor or "").strip().casefold()
    action_filter = (action or "").strip().casefold()

    matching_logs = [
        log
        for log in DEMO_AUDIT_LOGS
        if (not actor_filter or actor_filter in log.actorName.casefold())
        and (not action_filter or action_filter == log.action.casefold())
    ]

    return sorted(matching_logs, key=lambda log: log.timestamp, reverse=True)


@router.post(
    "/admin/access-review",
    response_model=CompanyAdminResponse,
    tags=["Administration & Audit"],
    summary="Record an Access Review",
)
async def record_access_review():
    audit_event = AuditLogItem(
        id=str(uuid4()),
        actorName="Company Account User",
        action="ACCESS_REVIEW_RECORDED",
        resourceId="company-access-review",
        timestamp=datetime.now(timezone.utc),
        description="Recorded completion of the demo Company access review.",
    )

    DEMO_ADMIN_SETTINGS.accessReviewStatus = "Reviewed"
    DEMO_AUDIT_LOGS.append(audit_event)

    return DEMO_ADMIN_SETTINGS


@router.patch(
    "/admin/security-config",
    response_model=CompanyAdminResponse,
    tags=["Administration & Audit"],
    summary="Update Demo Session Timeout",
)
async def update_session_timeout(update: SessionTimeoutUpdate):
    minutes = update.sessionTimeoutMinutes
    description = (
        "Cleared the demo session timeout."
        if minutes is None
        else f"Set the demo session timeout to {minutes} minutes."
    )

    audit_event = AuditLogItem(
        id=str(uuid4()),
        actorName="Company Account User",
        action="SESSION_TIMEOUT_UPDATED",
        resourceId="company-security-config",
        timestamp=datetime.now(timezone.utc),
        description=description,
    )

    DEMO_ADMIN_SETTINGS.sessionTimeoutMinutes = minutes
    DEMO_AUDIT_LOGS.append(audit_event)

    return DEMO_ADMIN_SETTINGS


@router.patch(
    "/admin/users/{operator_id}/maker-checker",
    response_model=AdminOperatorAssignment,
    tags=["Administration & Audit"],
    summary="Update Maker/Checker Assignment",
)
async def update_maker_checker_assignment(
    operator_id: str,
    update: MakerCheckerAssignmentUpdate,
):
    for operator in DEMO_ADMIN_SETTINGS.operatorAssignments:
        if operator.id != operator_id:
            continue

        audit_event = AuditLogItem(
            id=str(uuid4()),
            actorName="Company Account User",
            action="MAKER_CHECKER_ASSIGNMENT_UPDATED",
            resourceId=operator.id,
            timestamp=datetime.now(timezone.utc),
            description=(
                f"{operator.name}: maker {operator.canActAsMaker} → "
                f"{update.canActAsMaker}, checker {operator.canActAsChecker} → "
                f"{update.canActAsChecker}."
            ),
        )

        operator.canActAsMaker = update.canActAsMaker
        operator.canActAsChecker = update.canActAsChecker
        DEMO_AUDIT_LOGS.append(audit_event)

        return operator

    raise HTTPException(status_code=404, detail="Operator not found")
