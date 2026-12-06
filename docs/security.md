# Security model — M1

## Identity
JWTs are accepted only after signature verification against configured JWKS and validation of issuer, audience, expiry and required claims. Accepted algorithms are RS256 and ES256. Confirm the actual provider algorithm and claims in staging before deployment.

## Tenant isolation
- RLS is enabled and forced on organizations and memberships.
- The application connects as the non-superuser `auditor` role with NOBYPASSRLS.
- A dedicated NOLOGIN BYPASSRLS role owns only the narrowly scoped SECURITY DEFINER membership helper functions. It is not an application login.
- Each authenticated request opens a transaction and sets `app.user_id` with transaction-local `set_config(..., true)` from the verified JWT subject.
- Organization creation and initial owner membership insertion share one transaction.
- Missing membership is represented as 404 for organization detail requests.

## Before public production use
1. Verify DB roles, grants, function ownership and RLS policies against the deployed schema. Never use the postgres superuser in application configuration.
2. Configure JWKS URL, issuer, audience and signing algorithm; exercise key rotation and claim validation in staging.
3. Use managed secrets, TLS, private database/Redis networking, backups, restore drills and monitoring.
4. Restrict CORS to exact production origins; terminate TLS at a trusted ingress; configure rate limits and request-size limits.
5. Add audit logging with redaction, security alerting, dependency scanning, SAST and penetration tests.
6. Implement invitation and member-management workflows with explicit role transition rules before enabling member writes.
7. Add PostgreSQL integration tests with two independent users and two organizations; verify cross-tenant reads and writes are denied under the actual runtime DB role.

## Data handling
Never log bearer tokens, credentials, customer CRM records, uploaded file contents or signed URLs. Never place provider service-role keys in browser builds. The browser may contain only the provider's public/anon key.
