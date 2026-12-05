"""Safe JSON serialization helpers."""

import json
from datetime import date, datetime
from typing import Any


def json_default(obj: Any) -> Any:
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    return str(obj)


def safe_json_dumps(data: Any) -> str:
    return json.dumps(data, default=json_default)
