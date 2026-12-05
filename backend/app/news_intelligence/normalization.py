"""News normalization helpers."""

from datetime import datetime, timezone

from pydantic import BaseModel, Field


class RawNewsItem(BaseModel):
    title: str
    summary: str = ""
    source: str
    url: str = ""
    published_at: datetime | None = None
    symbols: list[str] = Field(default_factory=list)


def normalize_news_item(item: RawNewsItem) -> RawNewsItem:
    pub = item.published_at or datetime.now(timezone.utc)
    if pub.tzinfo is None:
        pub = pub.replace(tzinfo=timezone.utc)
    return RawNewsItem(
        title=" ".join(item.title.split()),
        summary=" ".join(item.summary.split()),
        source=item.source.strip(),
        url=item.url.strip(),
        published_at=pub.astimezone(timezone.utc),
        symbols=[s.upper().strip() for s in item.symbols],
    )
