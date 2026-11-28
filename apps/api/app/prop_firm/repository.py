import hashlib
from datetime import datetime, timezone
from uuid import uuid4

from app.prop_firm.extraction import extract_rule_candidates, extract_visible_text
from app.prop_firm.providers import get_provider
from app.prop_firm.schemas import SourceIngestRequest

def ingest_source(payload: SourceIngestRequest, database_url: str) -> dict:
    import psycopg
    provider = get_provider(payload.provider_slug)
    source_host = (payload.source_url.host or "").lower().rstrip(".")
    if source_host not in provider.allowed_hosts:
        raise ValueError("Source URL host is not an approved official provider host")
    content_hash = hashlib.sha256(payload.content.encode("utf-8")).hexdigest()
    retrieved_at = payload.retrieved_at or datetime.now(timezone.utc)
    extraction_text = extract_visible_text(payload.content, payload.content_type)
    candidates = extract_rule_candidates(extraction_text)
    document_id = str(uuid4())
    connection_url = database_url.replace("postgresql+psycopg://", "postgresql://", 1)

    with psycopg.connect(connection_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO prop_firm_providers
                (slug, name, website_url, ingestion_mode, automated_crawling_enabled)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (slug) DO UPDATE SET name=EXCLUDED.name,
                website_url=EXCLUDED.website_url, ingestion_mode=EXCLUDED.ingestion_mode,
                automated_crawling_enabled=EXCLUDED.automated_crawling_enabled""",
                (provider.slug, provider.name, provider.website_url,
                 provider.ingestion_mode, provider.automated_crawling_enabled),
            )
            cur.execute(
                """INSERT INTO prop_firm_source_documents
                (id, provider_slug, source_url, source_title, content_type,
                 content_sha256, content, retrieved_at, extraction_status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (provider_slug, source_url, content_sha256)
                DO UPDATE SET source_title=EXCLUDED.source_title RETURNING id""",
                (document_id, provider.slug, str(payload.source_url),
                 payload.source_title, payload.content_type, content_hash,
                 payload.content, retrieved_at, "candidate_extraction_complete"),
            )
            document_id = str(cur.fetchone()[0])
            for candidate in candidates:
                cur.execute(
                    """INSERT INTO prop_firm_rule_candidates
                    (document_id, rule_key, raw_value, evidence_excerpt, verification_status)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (document_id, rule_key, evidence_excerpt) DO NOTHING""",
                    (document_id, candidate.rule_key, candidate.raw_value,
                     candidate.evidence_excerpt, candidate.verification_status),
                )
    return {
        "document_id": document_id, "provider_slug": provider.slug,
        "source_url": str(payload.source_url), "content_sha256": content_hash,
        "character_count": len(payload.content), "candidate_count": len(candidates),
        "verification_status": "needs_human_review", "retrieved_at": retrieved_at,
    }
