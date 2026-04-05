from concurrent.futures import ThreadPoolExecutor, as_completed
from fetchers.rss import fetch_all_rss
from fetchers.mayor import fetch_mayor
from fetchers.dhs import fetch_dhs
from fetchers.omh import fetch_omh
from fetchers.oasas import fetch_oasas
from lib.tagger import tag_articles


def fetch_all_sources() -> dict:
    """
    Fetch all sources concurrently. Returns a dict with:
      - articles: list of Article dicts sorted newest-first
      - source_statuses: {source_id: {ok, error, count}}
    """
    tasks = {
        "mayor": fetch_mayor,
        "dhs": fetch_dhs,
        "omh": fetch_omh,
        "oasas": fetch_oasas,
    }

    results = []
    source_statuses = {}

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(fn): sid for sid, fn in tasks.items()}

        # Also submit each RSS feed as individual tasks
        for src in _rss_tasks():
            fut = executor.submit(src["fn"])
            futures[fut] = src["id"]

        for future in as_completed(futures):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                sid = futures[future]
                from fetchers.base import SourceResult
                results.append(SourceResult(source_id=sid, error=str(e)))

    # Build source_statuses and collect all articles
    all_articles = []
    for result in results:
        source_statuses[result.source_id] = {
            "ok": result.error is None,
            "error": result.error,
            "count": len(result.articles),
        }
        all_articles.extend(result.articles)

    # Deduplicate by id, sort newest-first
    seen = set()
    unique = []
    for article in all_articles:
        if article.id not in seen:
            seen.add(article.id)
            unique.append(article)

    unique.sort(key=lambda a: a.published_at, reverse=True)

    # Tag articles by topic using Claude API (best-effort, never breaks feed)
    tags_map = tag_articles(unique)
    for article in unique:
        article.tags = tags_map.get(article.id, [])

    return {
        "articles": unique,
        "source_statuses": source_statuses,
    }


def _rss_tasks():
    from fetchers.rss import RSS_SOURCES, fetch_rss
    return [
        {
            "id": src["id"],
            "fn": lambda s=src: fetch_rss(s["id"], s["label"], s["url"]),
        }
        for src in RSS_SOURCES
    ]
