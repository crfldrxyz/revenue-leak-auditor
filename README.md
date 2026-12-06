# Revenue Leak Auditor

M1 foundation for an agency-focused revenue leakage and operational efficiency diagnostic platform.

## M1 scope

This milestone provides a runnable workspace foundation: React/TypeScript application shell, FastAPI API, provider JWT verification, organization workspaces and membership, PostgreSQL row-level security, Docker development services, and CI checks.

It intentionally does **not** implement CRM ingestion, workflow execution, autonomous agents, financial analysis, findings, or reports. Those belong to later milestones.

## Stack

- Web: React 19, TypeScript, Vite, Tailwind CSS
- API: Python 3.12, FastAPI, SQLAlchemy async
- Database: PostgreSQL 16 with forced RLS
- Identity: Supabase-compatible JWT/JWKS validation
- Infrastructure: Docker Compose, Redis 7, GitHub Actions

## Local setup

For the web workspace, run these commands from the repository root:

```bash
npm install
npm run dev
```

Use `npm run build` for a production build and `npm run preview` to preview it locally. The root npm manifest manages `apps/web` as a workspace.

For the full Docker environment:

1. Copy `.env.example` to `.env`.
2. Replace the database superuser, application database, and Redis passwords with independent random secrets.
3. Set `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `AUTH_JWKS_URL`, and `AUTH_ISSUER` for the same Supabase project.
4. Confirm the project's JWT signing algorithm is supported (RS256 or ES256) and that its issuer/audience match the configured values.
5. Run `docker compose up --build`.
6. Open `http://localhost:5173`; API health endpoints are at `http://localhost:8000/health/live` and `/health/ready`.

The PostgreSQL init scripts run only for a new database volume. If you change initial database credentials or bootstrap SQL, recreate the local volume with `docker compose down -v` (this deletes local database data).

## Repository map

- `apps/web`: browser application
- `apps/api`: FastAPI service and tests
- `infrastructure/database`: database bootstrap and RLS policies
- `docs`: architecture, security model, M1 acceptance

## Important security notes

The API uses the non-superuser `auditor` database role with `NOBYPASSRLS`. A separate NOLOGIN BYPASSRLS role owns only the membership helper functions required to avoid recursive RLS evaluation. Do not configure the API to connect as `postgres` or another superuser.

Before production deployment, complete the unchecked verification items in [M1 acceptance](docs/m1-acceptance.md), including cross-tenant integration tests against PostgreSQL and a real identity-provider staging test. A successful build alone is not a production security certification.
