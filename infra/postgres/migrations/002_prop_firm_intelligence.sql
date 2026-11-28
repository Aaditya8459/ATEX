CREATE TABLE IF NOT EXISTS prop_firm_providers (
    slug TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    website_url TEXT NOT NULL,
    ingestion_mode TEXT NOT NULL,
    automated_crawling_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS prop_firm_source_documents (
    id UUID PRIMARY KEY,
    provider_slug TEXT NOT NULL REFERENCES prop_firm_providers(slug),
    source_url TEXT NOT NULL,
    source_title TEXT NOT NULL,
    content_type TEXT NOT NULL,
    content_sha256 CHAR(64) NOT NULL,
    content TEXT NOT NULL,
    retrieved_at TIMESTAMPTZ NOT NULL,
    extraction_status TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(provider_slug, source_url, content_sha256)
);

CREATE INDEX IF NOT EXISTS ix_prop_firm_sources_provider_time
    ON prop_firm_source_documents(provider_slug, retrieved_at DESC);

CREATE TABLE IF NOT EXISTS prop_firm_rule_candidates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES prop_firm_source_documents(id) ON DELETE CASCADE,
    rule_key TEXT NOT NULL,
    raw_value TEXT NOT NULL,
    evidence_excerpt TEXT NOT NULL,
    verification_status TEXT NOT NULL CHECK (
        verification_status IN ('needs_human_review', 'verified', 'rejected')
    ),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(document_id, rule_key, evidence_excerpt)
);

CREATE INDEX IF NOT EXISTS ix_prop_firm_candidates_document
    ON prop_firm_rule_candidates(document_id);
