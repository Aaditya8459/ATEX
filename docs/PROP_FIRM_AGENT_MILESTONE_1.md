# Prop Firm Intelligence Agent — Milestone 1

## Scope delivered

- Provider registry with FundingPips as the first provider.
- Provider contract is independent of the ingestion mechanism and can be extended for additional firms.
- Protected source-document ingestion endpoint on the existing FastAPI service.
- HTTPS-only source URLs restricted to the configured official provider host allowlist.
- Original source content and SHA-256 digest are persisted for provenance.
- HTML ingestion extracts visible text while excluding script, style and noscript content.
- Deterministic extraction produces reviewable candidates for daily drawdown, maximum drawdown, profit target, profit split, minimum trading days and payout frequency.
- Every candidate is `needs_human_review`; extraction never approves or publishes a rule.
- Duplicate document ingestion is idempotent on provider, URL and content hash.

## Deliberate limitations

- This milestone does not crawl FundingPips. Its published terms restrict automated crawling/scraping; automated crawling is disabled pending written authorization.
- Source content must be supplied from an authorized document or permitted source.
- PDF-to-text conversion is not included; provide extracted text as `text/plain`.
- Candidate extraction is deliberately conservative and is not a complete challenge/account model parser.
- Authentication currently uses a dedicated internal bearer token because the foundation scaffold does not yet provide a complete service-identity/OIDC middleware. Replace it with the platform service identity before production.
- PostgreSQL migration and persistence have not been executed in this environment; they must be applied and integration-tested against the user's local stack.

## Apply migration

From the repository root:

```bash
docker compose exec -T postgres psql -U atex -d atex < infra/postgres/migrations/002_prop_firm_intelligence.sql
```

Adjust the database user/name if your local `.env` overrides the defaults.

Set `PROP_FIRM_INGESTION_TOKEN` in the API environment to a long random secret and restart the API.

## API

List configured providers:

```bash
curl http://localhost:8000/api/v1/prop-firms/providers
```

Ingest an authorized source snapshot:

```bash
curl -X POST http://localhost:8000/api/v1/prop-firms/sources/ingest \
  -H "Authorization: Bearer $PROP_FIRM_INGESTION_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "provider_slug": "fundingpips",
    "source_url": "https://fundingpips.com/rules",
    "source_title": "Official rules document",
    "content_type": "text/plain",
    "content": "Paste text from an authorized official source here."
  }'
```

## Validation performed

- Python compilation of the API tree.
- Unit tests for provider registration, unknown provider rejection, conservative extraction, HTML visible-text parsing, HTTPS validation, blank-content rejection and API authorization.
- FastAPI smoke tests for provider listing and unauthenticated ingestion rejection.

See the milestone report delivered with this repository archive for the exact executed counts.
