from __future__ import annotations
import hashlib
import re
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
from .base import Article, SourceResult

SOURCE_ID = "oasas"
SOURCE_LABEL = "OASAS"
URL = "https://oasas.ny.gov/news"
BASE_URL = "https://oasas.ny.gov"

DATE_RE = re.compile(
    r"(January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+\d{1,2},?\s*\d{4}",
    re.IGNORECASE,
)


def _make_id(url: str) -> str:
    return hashlib.sha1(f"{SOURCE_ID}:{url}".encode()).hexdigest()


def _parse_date(date_str: str) -> datetime:
    date_str = re.sub(r"\s+", " ", date_str.strip())
    for fmt in ("%B %d, %Y", "%B %d %Y"):
        try:
            return datetime.strptime(date_str, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return datetime.now(timezone.utc)


def fetch_oasas() -> SourceResult:
    try:
        resp = requests.get(URL, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        articles = []
        for row in soup.select(".views-row"):
            title_div = row.select_one(".webny-teaser-title")
            if not title_div:
                continue
            link_tag = title_div.find("a")
            if not link_tag:
                continue

            title = link_tag.get_text(strip=True)
            href = link_tag.get("href", "")
            url = href if href.startswith("http") else BASE_URL + href

            # Date from .news-listing-date or .news-date-fieldwrapper
            date_str = ""
            date_el = row.select_one(".news-listing-date") or row.select_one(".news-date-fieldwrapper")
            if date_el:
                m = DATE_RE.search(date_el.get_text())
                if m:
                    date_str = m.group(0)

            if title and url:
                articles.append(Article(
                    id=_make_id(url),
                    source_id=SOURCE_ID,
                    source_label=SOURCE_LABEL,
                    title=title,
                    url=url,
                    published_at=_parse_date(date_str) if date_str else datetime.now(timezone.utc),
                ))

        return SourceResult(source_id=SOURCE_ID, articles=articles)
    except Exception as e:
        return SourceResult(source_id=SOURCE_ID, error=str(e))
