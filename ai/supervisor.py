from ai.contracts import AgentTask, AgentResult, TaskStatus

# Routing only: production model calls, durable checkpoints, identity propagation,
# approval gates and tracing are implemented in subsequent AI milestone work.
AGENT_ALLOWLIST = {
    "prop_firm_intelligence",
    "account_operations",
    "funding_payout",
    "trading_intelligence",
    "macro_research",
    "economic_event",
    "forex_gold",
    "scenario_analysis",
    "technical_analysis",
    "risk_intelligence",
    "research_knowledge",
    "notification_briefing",
}

def validate_task(task: AgentTask) -> None:
    if task.agent not in AGENT_ALLOWLIST:
        raise ValueError("Agent is not registered")
    if task.deadline_seconds < 1 or task.deadline_seconds > 600:
        raise ValueError("Task deadline outside allowed range")

async def dispatch(task: AgentTask) -> AgentResult:
    validate_task(task)
    # Fail closed until a specialist runtime is registered.
    return AgentResult(
        task_id=task.task_id,
        status=TaskStatus.queued,
        warnings=["No specialist runtime is configured in the foundation scaffold."],
        execution_metadata={"accepted": True, "runtime": "not_configured"},
    )
