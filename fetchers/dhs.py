import hashlib
import re
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
from .base import Article, SourceResult

SOURCE_ID = "dhs"
SOURCE_LABEL = "NYC DHS"
URL = "https://www.nyc.gov/site/dhs/about/press-releases.page"
BASE_URL = "https://www.nyc.gov"

DATE_RE = re.compile(
    r"(January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+\d{1,2},?\s*\d{4}",
    re.IGNORECASE,
)


def _make_id(url: str) -> str:
    return hashlib.sha1(f"{SOURCE_ID}:{url}".encode()).hexdigest()


def _parse_date(date_str: str) -> datetime:
    # Normalize: remove extra spaces, ensure comma before year
    date_str = re.sub(r"\s+", " ", date_str.strip())
    for fmt in ("%B %d, %Y", "%B %d %Y"):
        try:
            return datetime.strptime(date_str, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return datetime.now(timezone.utc)


def fetch_dhs() -> SourceResult:
    try:
        resp = requests.get(URL, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        content = soup.select_one(".span9 .span6") or soup.select_one(".about-description")
        if not content:
            content = soup

        articles = []
        current_year = datetime.now().year

        # Track year from <h2> headers
        for tag in content.find_all(["h2", "p"]):
            if tag.name == "h2":
                text = tag.get_text(strip=True)
                if text.isdigit():
                    current_year = int(text)
                continue

            # Check if this <p> contains both a date pattern and a link
            p_text = tag.get_text(" ", strip=True)
            link = tag.find("a")
            date_match = DATE_RE.search(p_text)

            if date_match and link:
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
                        published_at=_parse_date(date_match.group(0)),
                    ))
            elif date_match and not link:
                # Date-only paragraph — remember it for the next sibling
                pass  # handled below via next_sibling scan

        # Second pass: paired <p> pattern (date p → link p)
        if not articles:
            paragraphs = content.find_all("p")
            i = 0
            while i < len(paragraphs):
                p = paragraphs[i]
                p_text = p.get_text(strip=True)
                date_match = DATE_RE.search(p_text)
                if date_match and not p.find("a"):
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
                                    published_at=_parse_date(date_match.group(0)),
                                ))
                            i += 2
                            continue
                i += 1

        return SourceResult(source_id=SOURCE_ID, articles=articles)
    except Exception as e:
        return SourceResult(source_id=SOURCE_ID, error=str(e))
