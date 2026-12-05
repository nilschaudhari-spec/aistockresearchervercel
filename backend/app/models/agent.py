"""AI agent workflow execution, tasks, and checkpoint models."""

from sqlalchemy import Float, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class AgentWorkflowRun(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "agent_workflow_runs"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    request_text: Mapped[str] = mapped_column(String(1000), nullable=False)
    canonical_symbol: Mapped[str] = mapped_column(String(64), nullable=False)
    research_type: Mapped[str] = mapped_column(String(48), default="full_research", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="completed", nullable=False)
    execution_ms: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    state_snapshot: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class AgentTaskLog(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "agent_task_logs"

    workflow_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("agent_workflow_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    agent_name: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    execution_ms: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    output_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
