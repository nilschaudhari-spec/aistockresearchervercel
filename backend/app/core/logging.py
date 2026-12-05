"""Structured logging with correlation IDs and automatic secret masking."""

import contextvars
import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

correlation_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar(
    "correlation_id", default="-"
)

_SECRET_PATTERN = re.compile(
    r"(api[_-]?key|secret|password|token|authorization)\s*[:=]\s*['\"]?([^\s,'\"]+)",
    re.IGNORECASE,
)


def mask_secrets(value: str) -> str:
    """Redact sensitive credentials from log text."""
    return _SECRET_PATTERN.sub(r"\1=***REDACTED***", value)


class StructuredFormatter(logging.Formatter):
    """JSON log formatter with correlation ID and secret masking."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "correlation_id": correlation_id_ctx.get(),
            "message": mask_secrets(record.getMessage()),
        }
        if record.exc_info:
            payload["exception"] = mask_secrets(self.formatException(record.exc_info))
        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure root logging with structured JSON output."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    handler = logging.StreamHandler()
    handler.setFormatter(StructuredFormatter())
    root.handlers = [handler]
