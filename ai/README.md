# ATEX Agentic AI

The foundation deliberately separates:
- Supervisor/workflow orchestration
- Specialist agent implementations
- MCP tool/resource interfaces
- Model gateway and provider adapters
- RAG and memory
- Guardrails and evaluation

Agents must call domain services through authenticated tools. They must not connect directly to production databases. Use durable workflow state for long-running jobs and publish events through the event broker; MCP is not a replacement for the event bus.
