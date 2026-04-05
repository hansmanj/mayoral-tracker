import hashlib
from datetime import datetime, timezone
import requests
from .base import Article, SourceResult

SOURCE_ID = "mayor"
SOURCE_LABEL = "Mayor's Office"
API_URL = "https://www.nyc.gov/bin/nyc/articlesearch.json?pageSize=20&currentPage=1&types=press-releases"
BASE_URL = "https://www.nyc.gov"


def _make_id(url: str) -> str:
    return hashlib.sha1(f"{SOURCE_ID}:{url}".encode()).hexdigest()


def _parse_date(date_str: str) -> datetime:
    try:
        return datetime.strptime(date_str.strip(), "%B %d, %Y").replace(tzinfo=timezone.utc)
    except Exception:
        return datetime.now(timezone.utc)


def fetch_mayor() -> SourceResult:
    try:
        resp = requests.get(API_URL, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        data = resp.json()

        articles = []
        for item in data.get("results", []):
            title = item.get("title", "").strip()
            link = item.get("link", "").strip()
            date_str = item.get("articleDate", "")
            if not title or not link:
                continue
            url = link if link.startswith("http") else BASE_URL + link
            articles.append(Article(
                id=_make_id(url),
                source_id=SOURCE_ID,
                source_label=SOURCE_LABEL,
                title=title,
                url=url,
                published_at=_parse_date(date_str),
            ))

        return SourceResult(source_id=SOURCE_ID, articles=articles)
    except Exception as e:
        return SourceResult(source_id=SOURCE_ID, error=str(e))
