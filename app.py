import time
from datetime import datetime, timezone
from flask import Flask, render_template, jsonify
from config import SOURCE_REGISTRY
from lib.cache import get_cached, set_cached, ttl_remaining
from lib.feed import fetch_all_sources
from lib.summary import generate_summary

app = Flask(__name__)


def _get_feed_data() -> dict:
    cached = get_cached()
    if cached:
        return cached

    result = fetch_all_sources()
    summary = generate_summary(result["articles"])

    data = {
        "articles": [a.to_dict() for a in result["articles"]],
        "source_statuses": result["source_statuses"],
        "summary": summary,
        "cached_at": datetime.now(timezone.utc).isoformat(),
        "ttl": 15 * 60,
    }
    set_cached(data)
    return data


@app.route("/")
def index():
    data = _get_feed_data()
    return render_template(
        "index.html",
        articles=data["articles"],
        source_statuses=data["source_statuses"],
        summary=data["summary"],
        cached_at=data["cached_at"],
        sources=SOURCE_REGISTRY,
        ttl_remaining=ttl_remaining(),
    )


@app.route("/api/feed")
def api_feed():
    data = _get_feed_data()
    return jsonify({**data, "ttl_remaining": ttl_remaining()})


@app.route("/api/refresh", methods=["POST"])
def api_refresh():
    """Force a cache refresh."""
    from lib.cache import _cache
    _cache["expires_at"] = 0
    data = _get_feed_data()
    return jsonify({"ok": True, "article_count": len(data["articles"])})


if __name__ == "__main__":
    app.run(debug=True)
