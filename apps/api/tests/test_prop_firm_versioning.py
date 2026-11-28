import hashlib
import unittest
from uuid import uuid4

import psycopg

from app.config import settings
from app.prop_firm.repository import ingest_source
from app.prop_firm.schemas import SourceIngestRequest


class PropFirmVersioningIntegrationTests(unittest.TestCase):

    def setUp(self):
        self.source_url = (
            f"https://fundingpips.com/__atex_test__/versioning-{uuid4()}"
        )
        self.database_url = settings.database_url.replace(
            "postgresql+psycopg://",
            "postgresql://",
            1,
        )

    def tearDown(self):
        with psycopg.connect(self.database_url) as conn:
            conn.execute(
                """
                DELETE FROM prop_firm_source_documents
                WHERE provider_slug = 'fundingpips'
                  AND source_url = %s
                """,
                (self.source_url,),
            )

    def ingest(self, content):
        payload = SourceIngestRequest(
            provider_slug="fundingpips",
            source_url=self.source_url,
            source_title="ATEX Synthetic Versioning Integration Test",
            content_type="text/plain",
            content=content,
        )
        return ingest_source(payload, settings.database_url)

    def get_versions(self):
        with psycopg.connect(self.database_url) as conn:
            return conn.execute(
                """
                SELECT id, version_number, is_current,
                       supersedes_document_id, content_sha256
                FROM prop_firm_source_documents
                WHERE provider_slug = 'fundingpips'
                  AND source_url = %s
                ORDER BY version_number
                """,
                (self.source_url,),
            ).fetchall()

    def test_identical_content_reuses_latest_document(self):
        content = "Daily drawdown limit is 5%."

        first = self.ingest(content)

        with psycopg.connect(self.database_url) as conn:
            conn.execute(
                """
                UPDATE prop_firm_rule_candidates
                SET verification_status = 'verified'
                WHERE document_id = %s
                """,
                (first["document_id"],),
            )

        duplicate = self.ingest(content)

        self.assertEqual(first["document_id"], duplicate["document_id"])
        self.assertEqual(first["version_number"], 1)
        self.assertEqual(duplicate["version_number"], 1)
        self.assertTrue(duplicate["is_current"])

        with psycopg.connect(self.database_url) as conn:
            status = conn.execute(
                """
                SELECT verification_status
                FROM prop_firm_rule_candidates
                WHERE document_id = %s
                """,
                (first["document_id"],),
            ).fetchone()

        self.assertEqual(status[0], "verified")
        self.assertEqual(len(self.get_versions()), 1)

    def test_changed_content_creates_new_version_and_preserves_candidates(self):
        first = self.ingest("Daily drawdown limit is 5%.")
        second = self.ingest("Daily drawdown limit is 6%.")

        self.assertNotEqual(first["document_id"], second["document_id"])
        self.assertEqual(first["version_number"], 1)
        self.assertEqual(second["version_number"], 2)

        versions = self.get_versions()

        self.assertEqual(len(versions), 2)
        self.assertFalse(versions[0][2])
        self.assertTrue(versions[1][2])
        self.assertEqual(str(versions[1][3]), first["document_id"])

        with psycopg.connect(self.database_url) as conn:
            candidates = conn.execute(
                """
                SELECT d.version_number, c.raw_value,
                       c.verification_status
                FROM prop_firm_rule_candidates c
                JOIN prop_firm_source_documents d
                  ON d.id = c.document_id
                WHERE d.provider_slug = 'fundingpips'
                  AND d.source_url = %s
                ORDER BY d.version_number
                """,
                (self.source_url,),
            ).fetchall()

        self.assertEqual(
            {(row[0], row[1]) for row in candidates},
            {(1, "5%"), (2, "6%")},
        )
        self.assertTrue(
            all(row[2] == "needs_human_review" for row in candidates)
        )

    def test_historical_content_returning_creates_new_version(self):
        original_content = "Daily drawdown limit is 5%."
        changed_content = "Daily drawdown limit is 6%."

        first = self.ingest(original_content)
        second = self.ingest(changed_content)
        third = self.ingest(original_content)

        self.assertEqual(
            third["content_sha256"],
            hashlib.sha256(original_content.encode("utf-8")).hexdigest(),
        )
        self.assertEqual(third["version_number"], 3)
        self.assertTrue(third["is_current"])

        versions = self.get_versions()

        self.assertEqual(len(versions), 3)
        self.assertEqual([row[1] for row in versions], [1, 2, 3])

        self.assertFalse(versions[0][2])
        self.assertFalse(versions[1][2])
        self.assertTrue(versions[2][2])

        self.assertEqual(str(versions[1][3]), first["document_id"])
        self.assertEqual(str(versions[2][3]), second["document_id"])

        current_count = sum(1 for row in versions if row[2])
        self.assertEqual(current_count, 1)


if __name__ == "__main__":
    unittest.main()
