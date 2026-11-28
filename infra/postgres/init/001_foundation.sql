CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','closed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT NOT NULL UNIQUE,
    display_name TEXT,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','active','locked','disabled')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tenant_memberships (
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    user_id UUID NOT NULL REFERENCES users(id),
    role TEXT NOT NULL CHECK (role IN ('owner','admin','trader','analyst','viewer')),
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id,user_id)
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    actor_user_id UUID REFERENCES users(id),
    actor_type TEXT NOT NULL,
    action TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    resource_id TEXT,
    request_id TEXT,
    ip_address INET,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_audit_tenant_created ON audit_logs(tenant_id,created_at DESC);

CREATE TABLE IF NOT EXISTS integration_connections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    provider TEXT NOT NULL,
    connection_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'not_configured',
    secret_reference TEXT,
    scopes TEXT[] NOT NULL DEFAULT '{}',
    last_success_at TIMESTAMPTZ,
    last_error_code TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(tenant_id,provider,connection_name)
);

CREATE TABLE IF NOT EXISTS firms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name TEXT NOT NULL,
    website_url TEXT,
    dashboard_url TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(tenant_id,name)
);

CREATE TABLE IF NOT EXISTS trading_accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    firm_id UUID REFERENCES firms(id),
    provider_type TEXT NOT NULL CHECK (provider_type IN ('prop_firm','broker','exchange','manual')),
    account_type TEXT NOT NULL CHECK (account_type IN ('challenge','funded','live','demo','other')),
    external_account_ref TEXT,
    display_name TEXT NOT NULL,
    platform TEXT,
    currency CHAR(3) NOT NULL DEFAULT 'USD',
    initial_balance NUMERIC(20,8),
    status TEXT NOT NULL DEFAULT 'pending',
    timezone TEXT NOT NULL DEFAULT 'UTC',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_accounts_tenant_status ON trading_accounts(tenant_id,status);

CREATE TABLE IF NOT EXISTS account_ledger_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    account_id UUID NOT NULL REFERENCES trading_accounts(id),
    entry_type TEXT NOT NULL CHECK (entry_type IN ('deposit','withdrawal','pnl','commission','swap','fee','adjustment','payout')),
    amount NUMERIC(20,8) NOT NULL,
    currency CHAR(3) NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending','confirmed','failed','reversed')),
    external_reference TEXT,
    idempotency_key TEXT NOT NULL,
    effective_at TIMESTAMPTZ,
    source TEXT NOT NULL,
    evidence_object_key TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(tenant_id,idempotency_key)
);
CREATE INDEX IF NOT EXISTS ix_ledger_account_time ON account_ledger_entries(account_id,effective_at DESC);

CREATE TABLE IF NOT EXISTS provider_workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    account_id UUID REFERENCES trading_accounts(id),
    provider TEXT NOT NULL,
    workflow_type TEXT NOT NULL CHECK (workflow_type IN ('registration','account_creation','deposit','withdrawal')),
    status TEXT NOT NULL DEFAULT 'initiated',
    external_url TEXT,
    external_reference TEXT,
    idempotency_key TEXT NOT NULL,
    initiated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    completed_at TIMESTAMPTZ,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    UNIQUE(tenant_id,idempotency_key)
);

CREATE TABLE IF NOT EXISTS outbox_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    aggregate_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    schema_version INTEGER NOT NULL DEFAULT 1,
    payload JSONB NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    published_at TIMESTAMPTZ,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT
);
CREATE INDEX IF NOT EXISTS ix_outbox_pending ON outbox_events(occurred_at) WHERE published_at IS NULL;

-- Enable RLS now; API transaction middleware must SET LOCAL app.tenant_id before
-- querying tenant-owned tables. Policies are intentionally fail-closed.
ALTER TABLE firms ENABLE ROW LEVEL SECURITY;
ALTER TABLE trading_accounts ENABLE ROW LEVEL SECURITY;
ALTER TABLE account_ledger_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE provider_workflows ENABLE ROW LEVEL SECURITY;
ALTER TABLE integration_connections ENABLE ROW LEVEL SECURITY;

CREATE POLICY firms_tenant_isolation ON firms
USING (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid)
WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid);

CREATE POLICY accounts_tenant_isolation ON trading_accounts
USING (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid)
WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid);

CREATE POLICY ledger_tenant_isolation ON account_ledger_entries
USING (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid)
WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid);

CREATE POLICY provider_workflows_tenant_isolation ON provider_workflows
USING (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid)
WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid);

CREATE POLICY integrations_tenant_isolation ON integration_connections
USING (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid)
WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid);
