CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE TABLE organizations (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 name varchar(120) NOT NULL CHECK(length(trim(name))>=2),
 currency char(3) NOT NULL DEFAULT 'USD' CHECK(currency ~ '^[A-Z]{3}$'),
 created_by uuid NOT NULL,
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE memberships (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 organization_id uuid NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
 user_id uuid NOT NULL,
 role varchar(16) NOT NULL CHECK(role IN ('owner','admin','member','viewer')),
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(organization_id,user_id)
);
CREATE INDEX memberships_user_id_idx ON memberships(user_id);
CREATE INDEX memberships_org_id_idx ON memberships(organization_id);
CREATE FUNCTION app_current_user_id() RETURNS uuid LANGUAGE sql STABLE PARALLEL SAFE
AS $$ SELECT nullif(current_setting('app.user_id',true),'')::uuid $$;
CREATE FUNCTION app_is_org_member(target_org uuid) RETURNS boolean
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,public
AS $$ SELECT EXISTS(SELECT 1 FROM public.memberships m WHERE m.organization_id=target_org AND m.user_id=app_current_user_id()) $$;
CREATE FUNCTION app_is_org_admin(target_org uuid) RETURNS boolean
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,public
AS $$ SELECT EXISTS(SELECT 1 FROM public.memberships m WHERE m.organization_id=target_org AND m.user_id=app_current_user_id() AND m.role IN ('owner','admin')) $$;
GRANT USAGE ON SCHEMA public TO rla_policy_owner;
GRANT SELECT ON memberships TO rla_policy_owner;
-- Transfer helper ownership to a non-login BYPASSRLS role so FORCE RLS does not recurse.
GRANT CREATE ON SCHEMA public TO rla_policy_owner;
ALTER FUNCTION app_is_org_member(uuid) OWNER TO rla_policy_owner;
ALTER FUNCTION app_is_org_admin(uuid) OWNER TO rla_policy_owner;
REVOKE CREATE ON SCHEMA public FROM rla_policy_owner;
REVOKE ALL ON FUNCTION app_is_org_member(uuid) FROM PUBLIC;
REVOKE ALL ON FUNCTION app_is_org_admin(uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION app_is_org_member(uuid) TO auditor;
GRANT EXECUTE ON FUNCTION app_is_org_admin(uuid) TO auditor;
GRANT USAGE ON SCHEMA public TO auditor;
ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE organizations FORCE ROW LEVEL SECURITY;
ALTER TABLE memberships ENABLE ROW LEVEL SECURITY;
ALTER TABLE memberships FORCE ROW LEVEL SECURITY;
CREATE POLICY organizations_select_member ON organizations FOR SELECT USING(app_is_org_member(id) OR created_by=app_current_user_id());
CREATE POLICY organizations_insert_creator ON organizations FOR INSERT WITH CHECK(created_by=app_current_user_id());
CREATE POLICY organizations_update_admin ON organizations FOR UPDATE USING(app_is_org_admin(id)) WITH CHECK(app_is_org_admin(id));
CREATE POLICY memberships_select_member ON memberships FOR SELECT USING(user_id=app_current_user_id() OR app_is_org_member(organization_id));
CREATE POLICY memberships_insert_owner_bootstrap ON memberships FOR INSERT WITH CHECK(
 user_id=app_current_user_id() AND EXISTS(SELECT 1 FROM organizations o WHERE o.id=organization_id AND o.created_by=app_current_user_id())
);
CREATE POLICY memberships_manage_admin ON memberships FOR ALL USING(app_is_org_admin(organization_id)) WITH CHECK(app_is_org_admin(organization_id));
GRANT SELECT,INSERT,UPDATE ON organizations TO auditor;
GRANT SELECT,INSERT,UPDATE,DELETE ON memberships TO auditor;
