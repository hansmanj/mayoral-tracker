import hashlib
from datetime import datetime, timezone
import feedparser
from .base import Article, SourceResult

RSS_SOURCES = [
    {
        "id": "gothamist",
        "label": "Gothamist",
        "url": "https://gothamist.com/feed",
    },
    {
        "id": "thecity",
        "label": "The City",
        "url": "https://www.thecity.nyc/feed/",
    },
    {
        "id": "nytimes",
        "label": "NY Times",
        "url": "https://rss.nytimes.com/services/xml/rss/nyt/NYRegion.xml",
    },
    {
        "id": "citystate",
        "label": "City & State",
        "url": "https://www.cityandstateny.com/rss/all/",
    },
]


def _make_id(source_id: str, url: str) -> str:
    return hashlib.sha1(f"{source_id}:{url}".encode()).hexdigest()


def _parse_date(entry) -> datetime:
    if hasattr(entry, "published_parsed") and entry.published_parsed:
        return datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
    if hasattr(entry, "updated_parsed") and entry.updated_parsed:
        return datetime(*entry.updated_parsed[:6], tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def fetch_rss(source_id: str, label: str, url: str) -> SourceResult:
    try:
        feed = feedparser.parse(url)
        if feed.bozo and not feed.entries:
            raise ValueError(f"Feed parse error: {feed.bozo_exception}")

        articles = []
        for entry in feed.entries:
            link = entry.get("link", "")
            title = entry.get("title", "").strip()
            if not link or not title:
                continue
            articles.append(Article(
                id=_make_id(source_id, link),
                source_id=source_id,
                source_label=label,
                title=title,
                url=link,
                published_at=_parse_date(entry),
            ))

        return SourceResult(source_id=source_id, articles=articles)
    except Exception as e:
        return SourceResult(source_id=source_id, error=str(e))


def fetch_all_rss() -> list:
    results = []
    for src in RSS_SOURCES:
        results.append(fetch_rss(src["id"], src["label"], src["url"]))
    return results
