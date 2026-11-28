import unittest
from pydantic import ValidationError
from app.prop_firm.providers import get_provider
from app.prop_firm.extraction import extract_rule_candidates, extract_visible_text
from app.prop_firm.schemas import SourceIngestRequest

class ProviderTests(unittest.TestCase):
    def test_fundingpips_registered_with_crawling_disabled(self):
        provider = get_provider("fundingpips")
        self.assertEqual(provider.name, "FundingPips")
        self.assertFalse(provider.automated_crawling_enabled)

    def test_unknown_provider_rejected(self):
        with self.assertRaises(ValueError):
            get_provider("unknown-firm")


class ExtractionTests(unittest.TestCase):

    def test_all_six_rule_values_extracted_correctly(self):
        text = """
        ATEX SYNTHETIC INTEGRATION TEST ONLY.
        Daily drawdown: 5% (synthetic test value).
        Maximum drawdown: 10% (synthetic test value).
        Profit target: 8% (synthetic test value).
        Profit split: 80% (synthetic test value).
        Minimum trading days: 5 (synthetic test value).
        Payout frequency: bi-weekly (synthetic test value).
        """

        candidates = extract_rule_candidates(text)

        actual = {
            item.rule_key: item.raw_value
            for item in candidates
        }

        expected = {
            "daily_drawdown": "5%",
            "maximum_drawdown": "10%",
            "profit_target": "8%",
            "profit_split": "80%",
            "minimum_trading_days": "5",
            "payout_frequency": "bi-weekly",
        }

        self.assertEqual(actual, expected)

    def test_candidates_require_human_review(self):
        text = (
            "Daily drawdown limit is 5%. "
            "Maximum drawdown is 10%. "
            "Profit target is 8%."
        )

        candidates = extract_rule_candidates(text)

        keys = {item.rule_key for item in candidates}

        self.assertTrue({
            "daily_drawdown",
            "maximum_drawdown",
            "profit_target",
        }.issubset(keys))

        self.assertTrue(
            all(
                item.verification_status == "needs_human_review"
                for item in candidates
            )
        )

    def test_raw_value_is_separate_from_evidence(self):
        text = "Daily drawdown limit is 5%."

        candidates = extract_rule_candidates(text)

        candidate = next(
            item for item in candidates
            if item.rule_key == "daily_drawdown"
        )

        self.assertEqual(candidate.raw_value, "5%")
        self.assertIn("Daily drawdown", candidate.evidence_excerpt)
        self.assertNotEqual(
            candidate.raw_value,
            candidate.evidence_excerpt,
        )

    def test_missing_percentage_does_not_create_candidate(self):
        text = "Daily drawdown limit applies to all accounts."

        candidates = extract_rule_candidates(text)

        self.assertEqual(candidates, [])

    def test_unrelated_text_returns_no_candidates(self):
        self.assertEqual(
            extract_rule_candidates("Welcome to the platform."),
            [],
        )

    def test_html_parser_ignores_script_and_style(self):
        html = (
            "<html><style>daily drawdown 99%</style>"
            "<body>Daily drawdown limit is 5%"
            "<script>max loss 99%</script></body></html>"
        )

        visible = extract_visible_text(html, "text/html")

        self.assertIn("Daily drawdown limit is 5%", visible)
        self.assertNotIn("99%", visible)

class SchemaTests(unittest.TestCase):
    def test_http_source_rejected(self):
        with self.assertRaises(ValidationError):
            SourceIngestRequest(provider_slug="fundingpips",
                source_url="http://fundingpips.com/rules",
                source_title="Rules", content="Daily drawdown is 5%")

    def test_blank_content_rejected(self):
        with self.assertRaises(ValidationError):
            SourceIngestRequest(provider_slug="fundingpips",
                source_url="https://fundingpips.com/rules",
                source_title="Rules", content="   ")

if __name__ == "__main__":
    unittest.main()
