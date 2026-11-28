import unittest
from fastapi.testclient import TestClient
from app.main import app

class PropFirmApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_provider_registry_endpoint(self):
        response = self.client.get("/api/v1/prop-firms/providers")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["slug"], "fundingpips")
        self.assertFalse(response.json()[0]["automated_crawling_enabled"])

    def test_ingestion_requires_internal_authorization(self):
        response = self.client.post("/api/v1/prop-firms/sources/ingest", json={
            "provider_slug": "fundingpips",
            "source_url": "https://fundingpips.com/rules",
            "source_title": "Official rules",
            "content": "Daily drawdown limit is 5%"
        })
        self.assertEqual(response.status_code, 401)

if __name__ == "__main__":
    unittest.main()
