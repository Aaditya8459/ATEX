# Reliability baseline

- Separate critical ingestion workers from AI and reporting workers.
- Use outbox publishing, idempotency keys, retry with exponential backoff and jitter, and dead-letter queues.
- Persist workflow checkpoints for long-running agent jobs.
- Use circuit breakers and bounded timeouts for provider/model calls.
- Backfill and reconcile MT5 deals after reconnect; do not trust only streaming delivery.
- Keep last-known-good market data and display freshness timestamps.
- Monitor queue age, MT5 sync lag, feed lag, API error rate, DB saturation, MCP failures and AI task latency.
- Test backup restoration, provider outages, duplicate events, worker restarts and network partitions.
