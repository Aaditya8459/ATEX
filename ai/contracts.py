from enum import StrEnum
from typing import Any
from pydantic import BaseModel, Field

class TaskStatus(StrEnum):
    queued = "queued"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    timed_out = "timed_out"
    needs_approval = "needs_approval"

class AgentTask(BaseModel):
    task_id: str
    workflow_id: str
    tenant_id: str
    user_id: str
    agent: str
    task_type: str
    input: dict[str, Any] = Field(default_factory=dict)
    permissions: list[str] = Field(default_factory=list)
    deadline_seconds: int = 60

class AgentResult(BaseModel):
    task_id: str
    status: TaskStatus
    data: dict[str, Any] = Field(default_factory=dict)
    sources: list[dict[str, Any]] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    execution_metadata: dict[str, Any] = Field(default_factory=dict)
