from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, Field, StringConstraints


ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
LongText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]

FranchiseTier = Literal["Starter", "Professional", "Premier"]
ProductCategory = Literal[
    "Mutual Funds", "Loans", "Insurance", "Real Estate", "Venture Capital Services"
]
LicenceVerificationStatus = Literal["Verified", "Unverified", "Expired", "Missing"]
CommissionReconciliationStatus = Literal["Pending", "Reconciled"]
GrievanceStatus = Literal["Open", "In Review", "Escalated", "Resolved"]
MarketingItemType = Literal[
    "Brand Asset", "Marketing Material", "Communication Template", "Product Circular", "Announcement"
]
MarketingApprovalStatus = Literal["Pending Company Approval", "Approved", "Rejected"]


class CommissionByProduct(BaseModel):
    category: ProductCategory
    amount: float


class FR50Summary(BaseModel):
    franchiseCount: int
    franchiseActivationCount: int
    activeFranchiseRatioPct: int
    totalSalesVolume: float
    totalAum: float
    totalLoanDisbursals: float
    totalInsurancePremiums: float
    franchiseeChurnCount: int
    commissionByProduct: list[CommissionByProduct]


class GovernanceSnapshot(BaseModel):
    verifiedLicences: int
    totalLicences: int
    blockedLicences: int
    pendingMarketingAssets: int
    unresolvedGrievances: int
    activeProducts: int
    totalProducts: int


class CompanyOverviewResponse(BaseModel):
    fr50Summary: FR50Summary
    governance: GovernanceSnapshot
    openDecisions: list[str]


class FranchiseApplicationCreate(BaseModel):
    name: ShortText
    businessName: ShortText
    city: ShortText
    region: ShortText
    tier: FranchiseTier


class FranchiseTierUpdate(BaseModel):
    tier: FranchiseTier


class FranchiseListItem(BaseModel):
    id: UUID
    franchiseeCode: str
    name: str
    businessName: str
    city: str
    region: str | None
    tier: FranchiseTier
    onboardingStep: int
    onboardingStatus: str
    eligibilityStatus: str
    kycKybStatus: str
    businessVerificationStatus: str
    platformActivationStatus: str
    certificationStatus: str
    suspensionStatus: str
    suspensionReason: str | None
    exitStatus: str
    relationshipManager: str | None


class FranchiseAgreementListItem(BaseModel):
    id: str
    franchiseeId: str
    franchiseeCode: str
    franchiseeName: str
    documentTitle: str
    digitalStatus: Literal["Not Issued", "Pending Signature", "Digitally Signed"]
    signingAuthority: str | None
    franchiseFeeStatus: Literal["Pending Confirmation", "Paid", "Invoiced"]
    recurringFeeStatus: str | None
    updatedAt: datetime


class ProductCreate(BaseModel):
    name: ShortText
    category: ProductCategory
    partnerName: ShortText
    eligibilityRules: LongText
    rateCardSummary: LongText


ProductAvailability = Literal["Available", "Restricted", "Inactive"]


class ProductCatalogueItem(BaseModel):
    id: str
    name: str
    category: ProductCategory
    partnerName: str
    eligibilityRules: str | None
    requiredDocuments: list[str]
    rateCardSummary: str | None
    availabilityStatus: ProductAvailability
    commissionBasis: str | None


class ProductAvailabilityUpdate(BaseModel):
    availabilityStatus: ProductAvailability


class FranchiseTierListItem(BaseModel):
    tier: FranchiseTier
    intendedFor: str | None
    productsUnlocked: list[ProductCategory]
    franchiseFee: float | None
    monthlyPlatformFee: float | None


class FranchiseLicenceListItem(BaseModel):
    id: str
    franchiseeId: str
    franchiseeName: str
    productCategory: ProductCategory
    licenceType: str
    jurisdictionScope: str | None
    registrationNumber: str | None
    expiryDate: date | None
    verificationStatus: LicenceVerificationStatus


class LicenceVerificationUpdate(BaseModel):
    verificationStatus: Literal["Verified", "Unverified"]


CommissionPayoutStatus = Literal["Pending", "Paid"]


class CommissionListItem(BaseModel):
    id: str
    franchiseeId: str
    productCategory: ProductCategory
    grossCommissionAmount: int
    reconciliationStatus: CommissionReconciliationStatus
    payoutStatus: CommissionPayoutStatus


class CommissionRuleItem(BaseModel):
    id: UUID
    productCategory: ProductCategory
    partnerName: str
    tier: FranchiseTier
    slabDescription: str | None
    effectiveDate: date
    companySharePct: float | None
    lendrixSharePct: float | None
    franchiseeSharePct: float | None
    manufacturerRecipient: str | None
    clawbackWindow: str | None
    approvalStatus: str


CommissionStatementReconciliationStatus = Literal["Matched", "Discrepancy", "Pending Reconciliation"]


class CommissionStatementItem(BaseModel):
    id: UUID
    franchiseeId: UUID
    franchiseeName: str
    periodLabel: str
    grossManufacturerCommission: float | None
    companyShareAmount: float | None
    lendrixShareAmount: float | None
    franchiseeShareAmount: float | None
    tdsDeduction: float | None
    gstComponent: float | None
    clawbacks: float | None
    adjustments: float | None
    finalPayableAmount: float | None
    reconciliationStatus: CommissionStatementReconciliationStatus
    discrepancyNote: str | None
    makerCheckerStage: str
    makerActorId: UUID | None
    makerActor: str | None
    checkerActorId: UUID | None
    checkerActor: str | None
    payoutDate: date | None
    invoiceNumber: str | None


class CompanyCommissionResponse(BaseModel):
    commissionRules: list[CommissionRuleItem]
    commissionStatements: list[CommissionStatementItem]


class TrainingCourseListItem(BaseModel):
    id: str
    title: str
    category: str
    isRefresher: bool
    duration: str | None
    passScore: float | None
    owner: str
    administrator: str


class FranchiseTrainingRecord(BaseModel):
    id: str
    moduleId: str
    moduleTitle: str
    franchiseeId: str
    franchiseeName: str
    completionStatus: Literal["Not Started", "In Progress", "Completed"]
    assessmentScore: float | None
    certificateStatus: Literal["Not Issued", "Issued", "Expired"]
    completedAt: datetime | None


class CompanyTrainingResponse(BaseModel):
    trainingModules: list[TrainingCourseListItem]
    trainingProgress: list[FranchiseTrainingRecord]


class GrievanceListItem(BaseModel):
    id: str
    franchiseeId: str
    subject: str
    status: GrievanceStatus
    responses: list[str] = Field(default_factory=list)


class GrievanceResponseCreate(BaseModel):
    message: LongText
    status: GrievanceStatus | None = None


class MarketingItemCreate(BaseModel):
    title: ShortText
    type: MarketingItemType
    summary: LongText


class MarketingItem(BaseModel):
    id: str
    title: str
    type: MarketingItemType
    summary: str
    approvalStatus: MarketingApprovalStatus


class MarketingApprovalUpdate(BaseModel):
    approvalStatus: Literal["Approved", "Rejected"]


ManagementReportName = Literal[
    "Franchise Network", "Franchise Activation", "Sales", "AUM",
    "Loan Disbursals", "Insurance Premiums", "Franchisee Churn", "Commission by Product"
]


class ManagementReportRow(BaseModel):
    label: str
    value: int | float
    unit: Literal["count", "percent", "INR"]


class ManagementReportResponse(BaseModel):
    report: ManagementReportName
    rows: list[ManagementReportRow]


class MakerCheckerAssignmentUpdate(BaseModel):
    canActAsMaker: bool = Field(strict=True)
    canActAsChecker: bool = Field(strict=True)


class AdminOperatorAssignment(BaseModel):
    id: str
    name: str
    canActAsMaker: bool
    canActAsChecker: bool


class CompanyAdminResponse(BaseModel):
    sessionTimeoutMinutes: int | None
    accessReviewStatus: Literal["Pending Review", "Reviewed"]
    operatorAssignments: list[AdminOperatorAssignment]


class AuditLogItem(BaseModel):
    id: str
    actorName: str
    action: str
    resourceId: str
    timestamp: datetime
    description: str


class SessionTimeoutUpdate(BaseModel):
    sessionTimeoutMinutes: int | None = Field(..., gt=0, strict=True)
