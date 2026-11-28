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

    source_url = str(payload.source_url)
    content_hash = hashlib.sha256(payload.content.encode("utf-8")).hexdigest()
    retrieved_at = payload.retrieved_at or datetime.now(timezone.utc)

    extraction_text = extract_visible_text(payload.content, payload.content_type)
    candidates = extract_rule_candidates(extraction_text)

    connection_url = database_url.replace(
        "postgresql+psycopg://",
        "postgresql://",
        1,
    )

    with psycopg.connect(connection_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO prop_firm_providers
                    (slug, name, website_url, ingestion_mode,
                     automated_crawling_enabled)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (slug) DO UPDATE SET
                    name = EXCLUDED.name,
                    website_url = EXCLUDED.website_url,
                    ingestion_mode = EXCLUDED.ingestion_mode,
                    automated_crawling_enabled =
                        EXCLUDED.automated_crawling_enabled
                """,
                (
                    provider.slug,
                    provider.name,
                    provider.website_url,
                    provider.ingestion_mode,
                    provider.automated_crawling_enabled,
                ),
            )

            # Serialize ingestion for this provider and source URL.
            cur.execute(
                """
                SELECT pg_advisory_xact_lock(
                    hashtext(%s),
                    hashtext(%s)
                )
                """,
                (provider.slug, source_url),
            )

            # Get the latest version, including historical versions.
            cur.execute(
                """
                SELECT id, version_number, content_sha256, retrieved_at
                FROM prop_firm_source_documents
                WHERE provider_slug = %s AND source_url = %s
                ORDER BY version_number DESC
                LIMIT 1
                FOR UPDATE
                """,
                (provider.slug, source_url),
            )

            latest = cur.fetchone()

            if latest and latest[2].strip() == content_hash:
                # Identical to the latest version: reuse it.
                document_id = str(latest[0])
                version_number = latest[1]
                stored_retrieved_at = latest[3]

            else:
                # New content: create the next chronological version.
                previous_document_id = None

                if latest:
                    previous_document_id = latest[0]
                    version_number = latest[1] + 1

                    cur.execute(
                        """
                        UPDATE prop_firm_source_documents
                        SET is_current = FALSE
                        WHERE id = %s
                        """,
                        (previous_document_id,),
                    )
                else:
                    version_number = 1

                new_document_id = uuid4()

                cur.execute(
                    """
                    INSERT INTO prop_firm_source_documents
                        (
                            id, provider_slug, source_url, source_title,
                            content_type, content_sha256, content,
                            retrieved_at, extraction_status,
                            version_number, is_current,
                            supersedes_document_id
                        )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id, retrieved_at
                    """,
                    (
                        new_document_id,
                        provider.slug,
                        source_url,
                        payload.source_title,
                        payload.content_type,
                        content_hash,
                        payload.content,
                        retrieved_at,
                        "candidate_extraction_complete",
                        version_number,
                        True,
                        previous_document_id,
                    ),
                )

                inserted = cur.fetchone()
                document_id = str(inserted[0])
                stored_retrieved_at = inserted[1]

                # New versions receive fresh candidates requiring review.
                for candidate in candidates:
                    cur.execute(
                        """
                        INSERT INTO prop_firm_rule_candidates
                            (
                                document_id, rule_key, raw_value,
                                evidence_excerpt, verification_status
                            )
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT
                            (document_id, rule_key, evidence_excerpt)
                        DO NOTHING
                        """,
                        (
                            document_id,
                            candidate.rule_key,
                            candidate.raw_value,
                            candidate.evidence_excerpt,
                            candidate.verification_status,
                        ),
                    )

            cur.execute(
                """
                SELECT COUNT(*)
                FROM prop_firm_rule_candidates
                WHERE document_id = %s
                """,
                (document_id,),
            )
            candidate_count = cur.fetchone()[0]

    return {
        "document_id": document_id,
        "provider_slug": provider.slug,
        "source_url": source_url,
        "content_sha256": content_hash,
        "version_number": version_number,
        "is_current": True,
        "character_count": len(payload.content),
        "candidate_count": candidate_count,
        "verification_status": "needs_human_review",
        "retrieved_at": stored_retrieved_at,
    }
