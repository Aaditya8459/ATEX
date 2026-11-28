BEGIN;

ALTER TABLE prop_firm_source_documents
    DROP CONSTRAINT prop_firm_source_documents_provider_slug_source_url_content_key;

CREATE INDEX ix_prop_firm_source_content_hash
    ON prop_firm_source_documents(provider_slug, source_url, content_sha256);

COMMIT;
