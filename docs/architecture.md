# Architecture — M1

## Product boundary
This milestone delivers a secure workspace foundation for a diagnostic-only agency SaaS. It does not connect to or mutate customer CRM/workflow systems and does not execute customer workflows.

## Topology
- `apps/web`: React + TypeScript SPA; Supabase Auth client; bearer access tokens sent to the API.
- `apps/api`: FastAPI modular monolith; JWT verification and organization authorization.
- PostgreSQL: source of truth; tenant-owned rows require organization scope and RLS.
- Redis: provisioned for later background processing; no worker is enabled in M1.

## Request security
1. The browser authenticates with the configured identity provider.
2. The API verifies JWT signature against configured JWKS, issuer, audience, expiry and subject.
3. User UUID is derived only from the verified `sub` claim.
4. Each authenticated DB transaction sets transaction-local `app.user_id` from that principal.
5. PostgreSQL RLS is the final tenant boundary; application filters are not a substitute.

## M1 data model
- `organizations`: agency workspace, creator, configurable ISO-4217 currency code.
- `memberships`: user-to-organization relation and role.

Future entities (audits, source files, records, assumptions, agent runs, findings, evidence, calculations, reports and audit events) are deferred until their lifecycle and access policies are specified.

## Local development
Copy `.env.example` to `.env`; replace all secrets and configure provider values. Run `docker compose up --build`. The database initialization scripts run only when the PostgreSQL volume is first created. To recreate a clean local database, `docker compose down -v` deletes local database and Redis data.
