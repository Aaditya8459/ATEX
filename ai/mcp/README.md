# MCP server boundaries

Each MCP server should expose a narrow domain surface:
- business: firms, account records and rule documents
- funding: deposit and payout status (sensitive writes require approval)
- trading: trades, positions, snapshots and risk read models
- market: calendar, prices, macro series and news references
- research: approved document retrieval and historical event studies
- chart: chart context, indicators and annotation operations
- notification: create alert and inspect delivery status

Implement separate server identities, user/tenant authorization on every call, schema validation, rate limits, timeouts and audit events. Never expose SQL execution, arbitrary URL fetching, credential retrieval or unrestricted payment/trading actions as tools.
