# ADR 0001 — ATEX foundation decisions

Status: Accepted as implementation baseline

- Responsive web first; mobile-native apps are not part of milestone 1.
- Personal-first but tenant-aware data model.
- Hybrid charting adapter to avoid hard-coupling the application to a single chart vendor.
- Hybrid AI architecture; model providers are abstracted behind a gateway.
- Full asset-class-aware instrument model, while data providers are configured incrementally.
- MCP for agent tools/resources; message broker for asynchronous event delivery.
- PostgreSQL is the financial/operational source of truth.
- No autonomous trade execution in the research/analysis agent system.
