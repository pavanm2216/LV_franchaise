# Three-dashboard API coverage and known limitations

| Dashboard | Module | Existing table(s) | API family | Notes |
|---|---|---|---|---|
| Arjun | Overview | FRANCHISES, LEADS, CUSTOMERS, TRANSACTIONS, COMMISSION_STATEMENTS, TRAINING_PROGRESS, SERVICE_TICKETS | /api/v1/franchisee/dashboard/overview | Returns franchise profile, counts, commission total, licences JSON |
| Arjun | Profile | FRANCHISES, FRANCHISE_TIERS | /api/v1/franchisee/profile | Existing row fields |
| Arjun | Leads | LEADS, PRODUCTS | /api/v1/franchisee/leads | Franchise-scoped leads |
| Arjun | Customers | CUSTOMERS | /api/v1/franchisee/customers | Franchise-scoped customers |
| Arjun | Products | PRODUCTS, TRANSACTIONS, CUSTOMERS, FRANCHISES.licences | /api/v1/franchisee/products | Catalogue + eligibility check |
| Arjun | Transactions | TRANSACTIONS | /api/v1/franchisee/transactions | Franchise-scoped |
| Arjun | Commissions | COMMISSION_STATEMENTS, COMMISSION_RULES | /api/v1/franchisee/commissions | Franchise statements / global rules |
| Arjun | Training | TRAINING_MODULES, TRAINING_PROGRESS | /api/v1/franchisee/training | Franchise progress |
| Arjun | Service Desk | SERVICE_TICKETS, TICKET_RESPONSES | /api/v1/franchisee/service-desk | Franchise tickets |
| Arjun | Marketing | MARKETING_ASSETS, MARKETING_ACKNOWLEDGEMENTS | /api/v1/franchisee/marketing | Shared catalogue; acknowledgements remain write-disabled |
| Arjun | Compliance | FRANCHISES.licences JSONB | /api/v1/franchisee/compliance | Reuses existing JSONB column |
| Neha | Overview | Same franchise-scoped tables | /api/v1/neha/dashboard/overview | Same data contract |
| Neha | Profile | FRANCHISES.agreements JSONB | /api/v1/neha/franchise-profile | Reuses existing JSONB column |
| Neha | Leads / Customers / Products / Transactions / Commissions / Training / Service Desk / Marketing / Compliance | Same tables as Arjun | Existing /api/neha and /api/v1/neha prefixes | Existing route prefixes retained |
| Staff | Account / Permissions | USERS | /api/v1/staff | USERS currently empty; not testable with real staff record |
| Staff | Assigned activities | No staff assignment relation in current schema | /api/v1/staff | Returns 501; cannot safely infer assignments |

All listed endpoints are GET/read-only unless the existing route explicitly returns 405 for writes. Verify exact endpoints in Swagger before connecting UI.


## CRUD implementation status (updated)
Operational franchise-owned tables now expose DB-backed writes where the schema supports them:
- LEADS: full CRUD.
- CUSTOMERS: full CRUD, including field-scoped KYC/profile/consent PATCH operations.
- SERVICE_TICKETS: create/read/replace/patch/delete on the franchisee tickets path; Neha alias CRUD.
- TRANSACTIONS: create/read/replace/patch; DELETE intentionally withheld to protect financial history.
- TRAINING_PROGRESS: create/read/replace/patch; DELETE intentionally withheld to preserve certification history.

These routes use existing tables only, enforce franchise scoping, and honor DB_READ_ONLY. No migration or new table is created.
Dashboard aggregates, product catalogue, commission calculations/statements, marketing catalogue, and JSONB compliance views remain GET-only because they are derived/shared/financial or lack a safe independent child-table contract. This is intentional, not a missing CRUD switch.
