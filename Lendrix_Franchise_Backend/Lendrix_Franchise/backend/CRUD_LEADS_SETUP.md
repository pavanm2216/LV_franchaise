# Leads CRUD setup

## Changed files
- `app/routers/franchisee_leads.py`: GET list/detail/options, POST, PUT, PATCH, DELETE.
- `app/db/session.py`: DB_READ_ONLY environment safety switch (defaults to true).
- `.env.example`: documents DB_READ_ONLY.

## Configure
Copy `.env.example` to `.env`, fill DATABASE_URL locally. Do not share `.env` or credentials in chat.
Keep `DB_READ_ONLY=true` until a current backup/snapshot is confirmed and you explicitly approve a write test.
To enable writes later, set `DB_READ_ONLY=false` in `backend/.env`, restart Uvicorn, and verify `/api/health/db` returns `transaction_read_only: off`.
This switch does not grant database privileges; the PostgreSQL role must independently have required INSERT/UPDATE/DELETE permissions.

## Swagger routes
- GET `/api/v1/franchisee/leads?franchise_id=<existing UUID>`
- GET `/api/v1/franchisee/leads/{record_id}?franchise_id=<existing UUID>`
- GET `/api/v1/franchisee/leads/options?franchise_id=<existing UUID>`
- POST `/api/v1/franchisee/leads`
- PUT `/api/v1/franchisee/leads/{lead_id}`
- PATCH `/api/v1/franchisee/leads/{lead_id}?franchise_id=<existing UUID>`
- DELETE `/api/v1/franchisee/leads/{lead_id}?franchise_id=<existing UUID>`

POST body fields follow the existing `LEADS` table: `franchise_id`, `lead_name`, `source`, `lead_date`, `territory_rule`, `product_line`, optional `status`.
All writes are franchise-scoped. DELETE permanently deletes the selected lead row; only delete a uniquely identifiable test record after verifying its ID.

## Important
This update implements CRUD for the Leads module only. Other dashboard modules remain unchanged and their write routes may still be disabled. No database migration or schema modification is included.
