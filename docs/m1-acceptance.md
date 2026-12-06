# M1 acceptance

- [x] Monorepo structure and documented product boundaries.
- [x] React/TypeScript application shell and sign-in state.
- [x] FastAPI app and health endpoints.
- [x] PostgreSQL organizations and memberships schema.
- [x] Forced row-level security policies.
- [x] Non-superuser API DB role with NOBYPASSRLS.
- [x] Dedicated NOLOGIN BYPASSRLS owner for narrowly scoped policy helper functions.
- [x] JWT verification configuration and principal extraction.
- [x] Transaction-local database principal context.
- [x] Organization create/list/detail API.
- [x] Docker Compose development topology and environment template.
- [x] Foundational API unit tests and CI workflow.
- [ ] Execute CI/build/test suite in a provisioned environment.
- [ ] Verify cross-tenant RLS behavior against PostgreSQL with two users and two organizations.
- [ ] Configure a real identity provider and verify signing algorithm and claims.

M1 is not release-accepted until the unchecked environment-dependent verification items pass. A successful Git commit is not evidence that runtime tests passed.
