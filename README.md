# ATEX — Foundation Milestone

Personal-first, multi-tenant-ready trading operations and intelligence platform.

## Decisions
- Responsive web application
- Hybrid charting integration boundary (licensed chart vendor + ATEX-owned tools)
- Hybrid AI (LLM gateway + RAG + specialist agents + deterministic analytics)
- All-market domain model: Forex, metals, indices, crypto, commodities
- MCP for agent-to-tool/resource access; RabbitMQ for asynchronous events
- PostgreSQL as transactional source of truth; Redis for cache; object storage planned

## Repository map
- `apps/api`: FastAPI application, health/readiness and versioned API boundary
- `apps/web`: Next.js responsive frontend shell
- `ai/`: supervisor, agent contracts and MCP server skeleton
- `packages/contracts`: event and API contracts
- `infra/`: Docker Compose and database initialization
- `docs/`: architecture, security, reliability and ADRs

## Quick start
Requirements: Docker Desktop, Python 3.11+ (optional for local API), Node.js 20+ (optional for local web).

1. Copy `.env.example` to `.env`.
2. Run `docker compose up --build`.
3. API health: http://localhost:8000/health
4. API docs: http://localhost:8000/docs
5. Web: http://localhost:3000

The initial Compose stack runs PostgreSQL, Redis, RabbitMQ, API and web. The API currently exposes health endpoints and a foundation status endpoint. Business modules are deliberately scaffolded behind explicit contracts rather than pretending external integrations are active.

## Local API development
```bash
cd apps/api
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Local web development
```bash
cd apps/web
npm install
npm run dev
```

## Important implementation boundaries
- No provider account is created unless an authorized provider API or official registration flow is used.
- Deposits are not marked successful without provider confirmation/reconciliation.
- MT5 ingestion, financial ledgers and AI workloads will run in separate worker pools.
- Agents do not receive direct database credentials. They use domain APIs through scoped MCP tools.
- No autonomous trade execution is included.
- Never commit `.env`, provider credentials, mailbox tokens or broker secrets.

## Next milestone
Implement Identity/Tenant service, PostgreSQL migrations with RLS, account/firm/funding domain APIs, transactional outbox and durable event publishing. Then add MT5 ingestion and provider integrations behind adapters.


## ATEX interface direction
The responsive dashboard follows the supplied visual reference: oversized lime typography, floating dark glass workspace, neon orbital mark, horizontal grouped navigation, hover dropdown menus, activity rail, AI composer, market coverage and metric cards. Navigation selection and module search are interactive. Provider integrations and live metrics remain placeholders until connected.

## Frontend QA

```bash
cd apps/web
npm install
npm run lint
npm test
npm run build
```

Golden Cream is the default theme for a fresh browser profile. A saved Golden Black preference is restored before first paint. If browser storage is unavailable, the theme remains functional for the current session.


## Prop Firm Intelligence — first milestone

The existing FastAPI service exposes `GET /api/v1/prop-firms/providers` and a protected `POST /api/v1/prop-firms/sources/ingest` endpoint. FundingPips is the first registered provider; the provider registry supports additional firms.

Apply `infra/postgres/migrations/002_prop_firm_intelligence.sql` to PostgreSQL before ingestion. Set `PROP_FIRM_INGESTION_TOKEN` in the API environment. The ingestion endpoint accepts source text supplied from an authorized document or permitted source. It does not crawl FundingPips automatically. Automated crawling remains disabled pending explicit permission.

Extracted items are rule candidates, not authoritative rules. Every candidate is marked `needs_human_review`; no candidate is published as verified policy automatically.

Run focused tests from `apps/api` with `python -m unittest discover -s tests -v`.
