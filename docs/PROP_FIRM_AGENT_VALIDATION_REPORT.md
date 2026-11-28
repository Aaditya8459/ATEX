# Prop Firm Intelligence Agent — Validation Report

## Release decision

`PARTIALLY VALIDATED — MORE TESTING REQUIRED`

## Implemented identity

- Agent: ATEX Prop Firm Intelligence
- Milestone: 1 — provider registry and authorized source ingestion
- Provider configured: FundingPips
- Service integration: existing FastAPI application at `apps/api`
- Automated website crawling: disabled

## Executed checks

| Check | Result |
|---|---|
| Python compilation (`compileall` on `apps/api`) | Passed |
| Provider registry and unsupported-provider tests | Passed |
| Candidate extraction and abstention/review-state tests | Passed |
| HTML visible-text parsing test | Passed |
| HTTPS and blank-content schema validation | Passed |
| FastAPI provider-list endpoint smoke test | Passed |
| Ingestion authorization rejection smoke test | Passed |
| Total focused automated tests | 9 passed, 0 failed |

## Not executed / blocked

- Docker image build and Compose startup: Docker CLI is unavailable in this execution environment.
- PostgreSQL migration execution and persistence integration tests: no running PostgreSQL service was available.
- Full API ingestion with database write: not executed.
- External FundingPips crawling: intentionally not implemented; automated crawling remains disabled pending explicit permission.
- Accuracy benchmarking against a labelled FundingPips dataset: not yet available and not claimed.
- Tenant-aware administrative identity and production service authentication: not yet implemented in the foundation.

## Scope and safety

The ingestion API accepts caller-supplied source content and validates HTTPS plus the registered provider host. It stores a content hash and source snapshot. Extracted rule candidates remain `needs_human_review`; this milestone does not create authoritative rules or make financial calculations.

## Next acceptance work

1. Apply migration `002_prop_firm_intelligence.sql` to local PostgreSQL.
2. Run database-backed ingestion and idempotency tests.
3. Add document parsing for permitted PDF sources.
4. Expand FundingPips labelled extraction fixtures across every challenge model and rule category.
5. Add human review and verified-rule versioning workflows.
6. Replace the internal bearer-token gate with ATEX service identity and audit logging.
7. Obtain written authorization before enabling any automated crawler.
