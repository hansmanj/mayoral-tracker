import time

CACHE_TTL = 15 * 60  # 15 minutes in seconds

_cache = {
    "data": None,
    "expires_at": 0,
}


def is_valid() -> bool:
    return _cache["data"] is not None and time.time() < _cache["expires_at"]


def get_cached():
    if is_valid():
        return _cache["data"]
    return None


def set_cached(data: dict):
    _cache["data"] = data
    _cache["expires_at"] = time.time() + CACHE_TTL


def ttl_remaining() -> int:
    """Seconds until cache expires. 0 if already expired."""
    remaining = _cache["expires_at"] - time.time()
    return max(0, int(remaining))
