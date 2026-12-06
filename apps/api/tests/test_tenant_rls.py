import asyncio
import os
from pathlib import Path
from uuid import uuid4

import asyncpg
import pytest


@pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_ADMIN_URL") or not os.getenv("TEST_DATABASE_APP_URL"),
    reason="PostgreSQL RLS integration URLs are not configured",
)
def test_postgres_rls_blocks_cross_tenant_access():
    asyncio.run(_exercise_rls())


async def _exercise_rls():
    admin_url = os.environ["TEST_DATABASE_ADMIN_URL"]
    app_url = os.environ["TEST_DATABASE_APP_URL"]
    admin = await asyncpg.connect(admin_url)
    try:
        await admin.execute(
            "CREATE ROLE auditor LOGIN PASSWORD 'ci-auditor-password' "
            "NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS"
        )
        await admin.execute("CREATE ROLE rla_policy_owner NOLOGIN BYPASSRLS")
        migration = Path(__file__).parents[3] / "infrastructure" / "database" / "001_initial.sql"
        await admin.execute(migration.read_text())
    finally:
        await admin.close()

    user_a, user_b = uuid4(), uuid4()
    app = await asyncpg.connect(app_url)
    try:
        async with app.transaction():
            await app.execute("SELECT set_config('app.user_id', $1, true)", str(user_a))
            org_a = await app.fetchval(
                "INSERT INTO organizations(name,currency,created_by) VALUES('Tenant A','USD',$1) RETURNING id",
                user_a,
            )
            await app.execute(
                "INSERT INTO memberships(organization_id,user_id,role) VALUES($1,$2,'owner')",
                org_a, user_a,
            )
            assert await app.fetchval("SELECT count(*) FROM organizations") == 1

        async with app.transaction():
            await app.execute("SELECT set_config('app.user_id', $1, true)", str(user_b))
            assert await app.fetchval("SELECT count(*) FROM organizations") == 0
            assert await app.fetchval("SELECT count(*) FROM memberships") == 0

        denied = False
        try:
            async with app.transaction():
                await app.execute("SELECT set_config('app.user_id', $1, true)", str(user_b))
                await app.execute(
                    "INSERT INTO memberships(organization_id,user_id,role) VALUES($1,$2,'owner')",
                    org_a, user_b,
                )
        except asyncpg.InsufficientPrivilegeError:
            denied = True
        assert denied, "cross-tenant membership insertion must be denied by RLS"

        async with app.transaction():
            await app.execute("SELECT set_config('app.user_id', $1, true)", str(user_b))
            org_b = await app.fetchval(
                "INSERT INTO organizations(name,currency,created_by) VALUES('Tenant B','NGN',$1) RETURNING id",
                user_b,
            )
            await app.execute(
                "INSERT INTO memberships(organization_id,user_id,role) VALUES($1,$2,'owner')",
                org_b, user_b,
            )

        async with app.transaction():
            await app.execute("SELECT set_config('app.user_id', $1, true)", str(user_a))
            visible = await app.fetch("SELECT id FROM organizations ORDER BY id")
            assert [row["id"] for row in visible] == [org_a]
    finally:
        await app.close()
