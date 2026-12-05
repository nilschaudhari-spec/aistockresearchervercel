"""Base AI agent contract and common structured AgentOutput schema."""

from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any
import uuid

from pydantic import BaseModel, Field


class AgentOutput(BaseModel):
    agent_name: str
    task_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    status: str = "completed"  # completed, partial, failed, skipped
    summary: str
    findings: dict[str, Any] = Field(default_factory=dict)
    evidence: list[str] = Field(default_factory=list)
    data_timestamps: list[str] = Field(default_factory=list)
    confidence: float = Field(default=70.0, ge=0.0, le=100.0)
    limitations: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    execution_time_ms: float = 0.0


class BaseSpecialistAgent(ABC):
    name: str = "base_agent"

    @abstractmethod
    async def run(self, context: dict[str, Any]) -> AgentOutput:
        """Execute specialist analysis and return structured AgentOutput."""

    @staticmethod
    def now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()
