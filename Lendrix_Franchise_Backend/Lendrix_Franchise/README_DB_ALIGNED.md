# Lendrix – Existing DB aligned API package

## Scope
This package is prepared for the existing PostgreSQL `LV_FRANCHISE` schema export supplied by the user (19 business tables + `alembic_version`). It focuses on:
- Arjun / Franchisee dashboard APIs
- Neha dashboard APIs
- Staff API boundary and current limitations

## Database safety
- No SQL DDL or migration is executed by this application.
- SQLAlchemy mappings cover only the 19 existing business tables.
- Database connections are configured read-only (`default_transaction_read_only = on`).
- GET endpoints only return existing data. POST/PATCH/DELETE routes remain disabled.
- Do not put production credentials in source control. Copy `.env.example` to `.env` and set `DATABASE_URL` locally.

## Schema alignment changes
The previous model expected four tables absent from the supplied schema:
- `FRANCHISE_AGREEMENTS`
- `FRANCHISE_LICENCES`
- `PRODUCT_REQUIRED_DOCUMENTS`
- `TIER_PRODUCT_CATEGORIES`

This package reuses existing columns instead of creating those tables:
- `FRANCHISES.agreements` (JSONB)
- `FRANCHISES.licences` (JSONB)
- `PRODUCTS.required_documents` (text array)
- `FRANCHISE_TIERS.allowed_categories` (text array)

The ORM model now maps the exact 19 business table names and their exported column names. The three extra fields above are included in their existing table mappings.

## Important data limitations
1. The supplied `USERS` table had zero rows at the time of the user's count query. Do not expect account lookup or real staff user identity to work until authorized user records exist.
2. Existing database franchise rows were identified as Kiran Reddy and Meera Sharma. They are not proven to correspond to the frontend demo personas Arjun Mehta and Neha Varma. Never map these personas to those franchise IDs without the owner's confirmation.
3. The current schema has no staff-to-lead/customer assignment relation. Staff endpoints return HTTP 501 with a clear explanation rather than fabricating assigned activities.
4. The frontend originally used `src/demo/actions.ts` through `src/api/client.ts`. This package adds `src/api/productionClient.ts` as a real GET API client, but does not silently replace demo authentication or all dashboard state calls. Persona-to-franchise mapping and a full UI adapter are required before the screens can be truthfully called live-integrated.
5. The package is read-only. Creating leads/customers/orders, changing statuses, recording acknowledgements, staff assignments, etc. is not implemented against this read-only DB.

## Start backend
Windows PowerShell:
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env locally; do not share credentials.
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
Swagger:
`http://127.0.0.1:8000/docs`

Health:
`GET /api/health/db`
Expected `transaction_read_only`: `on`.

## Frontend API client configuration
At project root, create `.env.local`:
```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```
`src/api/productionClient.ts` provides read-only GET methods for Arjun and Neha franchise modules. It accepts a confirmed `FRANCHISES.id` as `franchiseId`. It is not yet wired into dashboard components because the demo persona-to-real-franchise mapping is unconfirmed and the existing login flow is demo-only.

## API route families
- Arjun: `/api/v1/franchisee/...`
- Neha: `/api/v1/neha/...` and `/api/neha/...` (kept compatible with existing router prefixes)
- Staff: `/api/v1/staff/...` (currently returns 501 for unsupported staff assignments/permissions)

## Verification performed on package
- Python source AST/compile syntax check.
- Static model/table-name comparison against the supplied CSV: 19 model tables, 19 database business tables; no table-name mismatch.
- Column-name comparison: no missing or extra mapped columns across those 19 tables.
- Runtime DB verification still must be run in the user's environment because this package does not contain production credentials and the runtime cannot access the user's PostgreSQL server.
