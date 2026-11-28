BEGIN;

ALTER TABLE prop_firm_source_documents
    ADD COLUMN IF NOT EXISTS version_number INTEGER,
    ADD COLUMN IF NOT EXISTS is_current BOOLEAN,
    ADD COLUMN IF NOT EXISTS supersedes_document_id UUID;

UPDATE prop_firm_source_documents
SET version_number = 1,
    is_current = TRUE
WHERE version_number IS NULL;

ALTER TABLE prop_firm_source_documents
    ALTER COLUMN version_number SET NOT NULL,
    ALTER COLUMN version_number SET DEFAULT 1,
    ALTER COLUMN is_current SET NOT NULL,
    ALTER COLUMN is_current SET DEFAULT TRUE;

ALTER TABLE prop_firm_source_documents
    ADD CONSTRAINT prop_firm_source_documents_version_positive
    CHECK (version_number > 0);

ALTER TABLE prop_firm_source_documents
    ADD CONSTRAINT prop_firm_source_documents_supersedes_fkey
    FOREIGN KEY (supersedes_document_id)
    REFERENCES prop_firm_source_documents(id);

CREATE UNIQUE INDEX uq_prop_firm_source_current
    ON prop_firm_source_documents(provider_slug, source_url)
    WHERE is_current = TRUE;

CREATE UNIQUE INDEX uq_prop_firm_source_version
    ON prop_firm_source_documents(provider_slug, source_url, version_number);

CREATE INDEX ix_prop_firm_source_supersedes
    ON prop_firm_source_documents(supersedes_document_id);

COMMIT;
