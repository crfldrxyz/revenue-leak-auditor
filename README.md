# Revenue Leak Auditor

M1 foundation for an agency-focused revenue leakage and operational efficiency diagnostic platform.

## Status

M1 establishes the application shell, API, authentication boundary, organization workspaces, PostgreSQL tenant isolation, local infrastructure, and foundational tests. Audit ingestion, analysis agents, and reporting are intentionally out of scope for this milestone.

## Stack

- Web: React, TypeScript, Vite, Tailwind CSS
- API: Python, FastAPI, SQLAlchemy
- Database: PostgreSQL with row-level security
- Auth: Supabase-compatible JWT verification through configured JWKS
- Infrastructure: Docker Compose, Redis

See `docs/architecture.md` and `docs/security.md` for implementation boundaries.
