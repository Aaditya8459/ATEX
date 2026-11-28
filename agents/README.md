# ATEX Specialist Agents

Specialist agents are independently deployable services. The first implementation milestone adds the Prop Firm Intelligence ingestion boundary to the existing API.

## Prop Firm Intelligence — milestone 1

- Provider registry with FundingPips registered as the first provider.
- Multi-firm provider adapter contract.
- Authorized source-document ingestion endpoint.
- Content hashing and source snapshot persistence.
- Conservative rule-candidate extraction.
- Candidate evidence is retained and all extracted candidates require human review.
- Automated crawling is disabled by default. No crawler, proxy rotation, browser evasion, or access-control bypass is implemented.

See `apps/api/app/prop_firm/` and `infra/postgres/migrations/002_prop_firm_intelligence.sql`.
