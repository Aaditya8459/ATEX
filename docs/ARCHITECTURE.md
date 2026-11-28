# ATEX Architecture Baseline

## Architectural principles
1. Domain services own their data and invariants.
2. PostgreSQL is the transactional source of truth.
3. Events communicate asynchronous state changes; MCP exposes authorized tools/resources to agents.
4. Agents never access databases directly.
5. Financial, trading and risk calculations are deterministic.
6. Provider integrations are adapters and may be unavailable without taking down core ATEX.
7. All tenant-owned data is tenant-scoped and access-controlled.

## Service boundaries
Identity/Tenant, Prop Firm, Account, Account Launchpad, Funding Ledger, Payout, Broker, MT5 Ingestion, Trade Ledger, Snapshots, Rules Intelligence, Email Intelligence, Market Data, Economic Calendar, News, Chart Data, Notifications, Analytics, Audit, Agent Gateway, Supervisor, Agent Runtime, MCP Gateway, RAG, Model Gateway, Evaluation.

## Communication
- Synchronous: authenticated HTTP APIs for request/response domain operations.
- Asynchronous: RabbitMQ initially, with durable events and retry/dead-letter handling.
- Agent tools: MCP servers backed by domain APIs.
- Long-running agent workflows: durable workflow state/checkpoints; never rely on in-memory task state.

## Charting
Hybrid adapter boundary. ATEX owns workspaces, annotations, alerts, overlays and domain-specific tools. The underlying chart vendor is replaceable subject to licensing and technical review.

## Market coverage
Instrument model must support asset class, base/quote currencies, contract specifications, venue/provider, precision, timezone/session calendar and symbol aliases. Initial configuration includes FX, precious metals, indices, crypto and commodities.
