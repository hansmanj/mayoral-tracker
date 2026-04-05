import hashlib
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
from .base import Article, SourceResult

SOURCE_ID = "doh"
SOURCE_LABEL = "NYC Health Dept"
URL = "https://www.nyc.gov/site/doh/about/press/recent-press-releases.page"
BASE_URL = "https://www.nyc.gov"


def _make_id(url: str) -> str:
    return hashlib.sha1(f"{SOURCE_ID}:{url}".encode()).hexdigest()


def _parse_date(date_str: str) -> datetime:
    try:
        return datetime.strptime(date_str.strip(), "%B %d, %Y").replace(tzinfo=timezone.utc)
    except Exception:
        return datetime.now(timezone.utc)


def fetch_doh() -> SourceResult:
    try:
        resp = requests.get(URL, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        # Find the main content column — old Bootstrap 2 grid
        content = soup.select_one(".span9 .span6") or soup.select_one(".about-description")
        if not content:
            # Fallback: search entire page
            content = soup

        articles = []
        paragraphs = content.find_all("p")

        i = 0
        while i < len(paragraphs):
            p = paragraphs[i]
            strong = p.find("strong")
            # Date paragraph: contains a <strong> with no link
            if strong and not p.find("a"):
                date_str = strong.get_text(strip=True)
                # Look for the next <p> with a link
                if i + 1 < len(paragraphs):
                    next_p = paragraphs[i + 1]
                    link = next_p.find("a")
                    if link:
                        title = link.get_text(strip=True)
                        href = link.get("href", "")
                        url = href if href.startswith("http") else BASE_URL + href
                        if title and url:
                            articles.append(Article(
                                id=_make_id(url),
                                source_id=SOURCE_ID,
                                source_label=SOURCE_LABEL,
                                title=title,
                                url=url,
                                published_at=_parse_date(date_str),
                            ))
                        i += 2
                        continue
            i += 1

        return SourceResult(source_id=SOURCE_ID, articles=articles)
    except Exception as e:
        return SourceResult(source_id=SOURCE_ID, error=str(e))
