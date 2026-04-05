from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Article:
    id: str
    source_id: str
    source_label: str
    title: str
    url: str
    published_at: datetime
    tags: list = field(default_factory=list)  # e.g. ["mental_health", "housing"]

    def to_dict(self):
        return {
            "id": self.id,
            "source_id": self.source_id,
            "source_label": self.source_label,
            "title": self.title,
            "url": self.url,
            "published_at": self.published_at.isoformat(),
            "tags": self.tags,
        }


@dataclass
class SourceResult:
    source_id: str
    articles: list = field(default_factory=list)
    error: str | None = None
