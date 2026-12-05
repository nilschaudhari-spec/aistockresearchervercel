"""Scanner sorting and pagination."""

from typing import Sequence

from app.schemas.scanner import ScannerResultItem


def rank_and_paginate(
    items: Sequence[ScannerResultItem],
    sort_by: str = "research_score",
    sort_desc: bool = True,
    page: int = 1,
    page_size: int = 25,
) -> tuple[list[ScannerResultItem], int]:
    allowed_fields = {
        "research_score",
        "technical_score",
        "risk_score",
        "price",
        "change_pct",
        "volume",
        "relative_volume",
        "symbol",
    }
    key_name = sort_by if sort_by in allowed_fields else "research_score"
    sorted_items = sorted(items, key=lambda item: getattr(item, key_name), reverse=sort_desc)
    total = len(sorted_items)
    start = max(0, (page - 1) * page_size)
    end = start + page_size
    return sorted_items[start:end], total
