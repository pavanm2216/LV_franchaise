"""SQLAlchemy mappings for the existing Lendrix production schema.
Generated from the supplied information_schema exports and confirmed key screenshots.
No database DDL or migration is performed by these mappings.
"""
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, BigInteger, SmallInteger, Numeric, Text, text, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.db.session import Base

class AuditLogs(Base):
    __tablename__ = "AUDIT_LOGS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    actor_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("USERS.id"),
        nullable=True,
    )

    actor_role = Column(
        Text,
        nullable=True,
    )

    action = Column(
        Text,
        nullable=False,
    )

    target_entity = Column(
        Text,
        nullable=False,
    )

    target_id = Column(
        Text,
        nullable=True,
    )

    detail = Column(
        Text,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class CommissionRules(Base):
    __tablename__ = "COMMISSION_RULES"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    product_category = Column(
        Text,
        nullable=False,
    )

    partner_name = Column(
        Text,
        nullable=False,
    )

    tier_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISE_TIERS.id"),
        nullable=False,
    )

    slab_description = Column(
        Text,
        nullable=True,
    )

    effective_date = Column(
        Date,
        nullable=False,
    )

    company_share_pct = Column(
        Numeric(18, 2),
        nullable=True,
    )

    lendrix_share_pct = Column(
        Numeric(18, 2),
        nullable=True,
    )

    franchisee_share_pct = Column(
        Numeric(18, 2),
        nullable=True,
    )

    manufacturer_recipient = Column(
        Text,
        nullable=True,
    )

    clawback_window = Column(
        Text,
        nullable=True,
    )

    approval_status = Column(
        Text,
        nullable=False,
    )


class CommissionStatements(Base):
    __tablename__ = "COMMISSION_STATEMENTS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    franchise_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISES.id"),
        nullable=False,
    )

    period_label = Column(
        Text,
        nullable=False,
    )

    gross_manufacturer_commission = Column(
        Numeric(18, 2),
        nullable=True,
    )

    company_share_amount = Column(
        Numeric(18, 2),
        nullable=True,
    )

    lendrix_share_amount = Column(
        Numeric(18, 2),
        nullable=True,
    )

    franchisee_share_amount = Column(
        Numeric(18, 2),
        nullable=True,
    )

    tds_deduction = Column(
        Numeric(18, 2),
        nullable=True,
    )

    gst_component = Column(
        Numeric(18, 2),
        nullable=True,
    )

    clawbacks = Column(
        Numeric(18, 2),
        nullable=True,
    )

    adjustments = Column(
        Numeric(18, 2),
        nullable=True,
    )

    final_payable_amount = Column(
        Numeric(18, 2),
        nullable=True,
    )

    reconciliation_status = Column(
        Text,
        nullable=False,
        server_default=text("'Pending Reconciliation'::text"),
    )

    discrepancy_note = Column(
        Text,
        nullable=True,
    )

    maker_checker_stage = Column(
        Text,
        nullable=False,
        server_default=text("'Draft'::text"),
    )

    maker_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("USERS.id"),
        nullable=True,
    )

    checker_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("USERS.id"),
        nullable=True,
    )

    payout_date = Column(
        Date,
        nullable=True,
    )

    invoice_number = Column(
        Text,
        nullable=True,
    )


class Customers(Base):
    __tablename__ = "CUSTOMERS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    franchise_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISES.id"),
        nullable=False,
    )

    full_name = Column(
        Text,
        nullable=False,
    )

    protected_ref = Column(
        Text,
        nullable=False,
    )

    pan_masked = Column(
        Text,
        nullable=True,
    )

    kyc_status = Column(
        Text,
        nullable=False,
        server_default=text("'Pending'::text"),
    )

    risk_profile = Column(
        Text,
        nullable=False,
    )

    consent_captured = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    consent_sms = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    consent_email = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    consent_whatsapp = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    pipeline_stage = Column(
        Text,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class ExternalIntegrations(Base):
    __tablename__ = "EXTERNAL_INTEGRATIONS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    key = Column(
        Text,
        nullable=False,
    )

    system_name = Column(
        Text,
        nullable=False,
    )

    category = Column(
        Text,
        nullable=False,
    )

    product_line = Column(
        Text,
        nullable=True,
    )

    status = Column(
        Text,
        nullable=False,
        server_default=text("'Not Connected'::text"),
    )

    operational_notes = Column(
        Text,
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class Franchises(Base):
    __tablename__ = "FRANCHISES"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    franchisee_code = Column(
        Text,
        nullable=False,
    )

    name = Column(
        Text,
        nullable=False,
    )

    business_name = Column(
        Text,
        nullable=False,
    )

    city = Column(
        Text,
        nullable=False,
    )

    region = Column(
        Text,
        nullable=True,
    )

    tier_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISE_TIERS.id"),
        nullable=False,
    )

    onboarding_step = Column(
        SmallInteger,
        nullable=False,
        server_default=text('1'),
    )

    onboarding_status = Column(
        Text,
        nullable=False,
        server_default=text("'Applied'::text"),
    )

    eligibility_status = Column(
        Text,
        nullable=False,
        server_default=text("'Pending'::text"),
    )

    kyc_kyb_status = Column(
        Text,
        nullable=False,
        server_default=text("'Pending'::text"),
    )

    business_verification_status = Column(
        Text,
        nullable=False,
        server_default=text("'Pending'::text"),
    )

    certification_status = Column(
        Text,
        nullable=False,
        server_default=text("'Pending'::text"),
    )

    platform_activation_status = Column(
        Text,
        nullable=False,
        server_default=text("'Inactive'::text"),
    )

    relationship_manager_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("USERS.id"),
        nullable=True,
    )

    bank_account_masked = Column(
        Text,
        nullable=True,
    )

    bank_verified = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    vc_approved_user = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    suspension_status = Column(
        Text,
        nullable=False,
        server_default=text("'None'::text"),
    )

    suspension_reason = Column(
        Text,
        nullable=True,
    )

    exit_status = Column(
        Text,
        nullable=False,
        server_default=text("'Active'::text"),
    )

    customer_reassignment_target = Column(
        Text,
        nullable=True,
    )

    final_settlement_status = Column(
        Text,
        nullable=True,
    )

    clawback_adjustment_note = Column(
        Text,
        nullable=True,
    )

    joined_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )




    agreements = Column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    licences = Column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))

class FranchiseTiers(Base):
    __tablename__ = "FRANCHISE_TIERS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    name = Column(
        Text,
        nullable=False,
    )

    intended_for = Column(
        Text,
        nullable=True,
    )

    franchise_fee = Column(
        Numeric(18, 2),
        nullable=True,
    )

    monthly_platform_fee = Column(
        Numeric(18, 2),
        nullable=True,
    )


    allowed_categories = Column(ARRAY(Text), nullable=False, server_default=text("'{}'::text[]"))

class Leads(Base):
    __tablename__ = "LEADS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    lead_name = Column(
        Text,
        nullable=False,
    )

    source = Column(
        Text,
        nullable=False,
    )

    lead_date = Column(
        Date,
        nullable=False,
    )

    franchise_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISES.id"),
        nullable=False,
    )

    territory_rule = Column(
        Text,
        nullable=False,
    )

    product_line = Column(
        Text,
        nullable=False,
    )

    status = Column(
        Text,
        nullable=False,
        server_default=text("'New'::text"),
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class MarketingAcknowledgements(Base):
    __tablename__ = "MARKETING_ACKNOWLEDGEMENTS"

    marketing_asset_id = Column(
        UUID(as_uuid=True),
        ForeignKey("MARKETING_ASSETS.id"),
        primary_key=True,
        nullable=False,
    )

    franchise_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISES.id"),
        primary_key=True,
        nullable=False,
    )

    acknowledged_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class MarketingAssets(Base):
    __tablename__ = "MARKETING_ASSETS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    title = Column(
        Text,
        nullable=False,
    )

    type = Column(
        Text,
        nullable=False,
    )

    summary = Column(
        Text,
        nullable=False,
    )

    compliance_checked = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    approval_status = Column(
        Text,
        nullable=False,
        server_default=text("'Pending Company Approval'::text"),
    )

    approved_by_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("USERS.id"),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class PlatformIncidents(Base):
    __tablename__ = "PLATFORM_INCIDENTS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    title = Column(
        Text,
        nullable=False,
    )

    description = Column(
        Text,
        nullable=False,
    )

    severity = Column(
        Text,
        nullable=False,
    )

    status = Column(
        Text,
        nullable=False,
        server_default=text("'Open'::text"),
    )

    logged_by_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("USERS.id"),
        nullable=True,
    )

    logged_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class Products(Base):
    __tablename__ = "PRODUCTS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    category = Column(
        Text,
        nullable=False,
    )

    name = Column(
        Text,
        nullable=False,
    )

    partner_name = Column(
        Text,
        nullable=False,
    )

    eligibility_rules = Column(
        Text,
        nullable=True,
    )

    rate_card_summary = Column(
        Text,
        nullable=True,
    )

    availability_status = Column(
        Text,
        nullable=False,
        server_default=text("'Inactive'::text"),
    )

    commission_basis = Column(
        Text,
        nullable=True,
    )



    required_documents = Column(ARRAY(Text), nullable=False, server_default=text("'{}'::text[]"))

class SecuritySettings(Base):
    __tablename__ = "SECURITY_SETTINGS"

    id = Column(
        SmallInteger,
        primary_key=True,
        nullable=False,
        server_default=text('1'),
    )

    session_timeout_minutes = Column(
        Integer,
        nullable=True,
    )

    updated_by_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("USERS.id"),
        nullable=True,
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class ServiceTickets(Base):
    __tablename__ = "SERVICE_TICKETS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    franchise_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISES.id"),
        nullable=False,
    )

    ticket_type = Column(
        Text,
        nullable=False,
    )

    category = Column(
        Text,
        nullable=True,
    )

    subject = Column(
        Text,
        nullable=False,
    )

    description = Column(
        Text,
        nullable=False,
    )

    status = Column(
        Text,
        nullable=False,
        server_default=text("'Open'::text"),
    )

    assigned_owner_role = Column(
        Text,
        nullable=True,
    )

    first_response_due_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    resolution_due_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class TicketResponses(Base):
    __tablename__ = "TICKET_RESPONSES"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    ticket_id = Column(
        UUID(as_uuid=True),
        ForeignKey("SERVICE_TICKETS.id"),
        nullable=False,
    )

    actor_user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("USERS.id"),
        nullable=False,
    )

    actor_role = Column(
        Text,
        nullable=False,
    )

    message = Column(
        Text,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )



class TrainingModules(Base):
    __tablename__ = "TRAINING_MODULES"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    title = Column(
        Text,
        nullable=False,
    )

    category = Column(
        Text,
        nullable=False,
    )

    is_refresher = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    duration_minutes = Column(
        Integer,
        nullable=True,
    )

    pass_score = Column(
        Numeric(18, 2),
        nullable=True,
    )


class TrainingProgress(Base):
    __tablename__ = "TRAINING_PROGRESS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    franchise_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISES.id"),
        nullable=False,
    )

    training_module_id = Column(
        UUID(as_uuid=True),
        ForeignKey("TRAINING_MODULES.id"),
        nullable=False,
    )

    completion_status = Column(
        Text,
        nullable=False,
        server_default=text("'Not Started'::text"),
    )

    assessment_score = Column(
        Numeric(18, 2),
        nullable=True,
    )

    certificate_status = Column(
        Text,
        nullable=False,
        server_default=text("'Not Issued'::text"),
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    certificate_expiry_date = Column(
        Date,
        nullable=True,
    )


class Transactions(Base):
    __tablename__ = "TRANSACTIONS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    franchise_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISES.id"),
        nullable=False,
    )

    customer_id = Column(
        UUID(as_uuid=True),
        nullable=True,
    )

    product_id = Column(
        UUID(as_uuid=True),
        ForeignKey("PRODUCTS.id"),
        nullable=False,
    )

    amount = Column(
        Numeric(18, 2),
        nullable=False,
    )

    workflow_summary = Column(
        Text,
        nullable=True,
    )

    manufacturer_status = Column(
        Text,
        nullable=False,
    )

    eligibility_status = Column(
        Text,
        nullable=False,
        server_default=text("'Awaiting Verification'::text"),
    )

    integration_source_status = Column(
        Text,
        nullable=True,
    )

    eligible_status_rule = Column(
        Text,
        nullable=True,
    )

    verified_source_reference = Column(
        Text,
        nullable=True,
    )

    commission_accrued = Column(
        Numeric(18, 2),
        nullable=False,
        server_default=text('0'),
    )

    post_sale_servicing = Column(
        JSONB,
        nullable=True,
    )

    vc_checklist = Column(
        JSONB,
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text('now()'),
    )


class Users(Base):
    __tablename__ = "USERS"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
    )

    email = Column(
        Text,
        nullable=False,
    )

    name = Column(
        Text,
        nullable=False,
    )

    role = Column(
        Text,
        nullable=False,
    )

    franchise_id = Column(
        UUID(as_uuid=True),
        ForeignKey("FRANCHISES.id"),
        nullable=True,
    )

    status = Column(
        Text,
        nullable=False,
        server_default=text("'Active'::text"),
    )

    can_act_as_maker = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    can_act_as_checker = Column(
        Boolean,
        nullable=False,
        server_default=text('false'),
    )

    last_access_review_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

