from __future__ import annotations

from cachetools import TTLCache


class ResultCache:
    def __init__(self, maxsize: int, ttl_seconds: int) -> None:
        self._cache = TTLCache(maxsize=maxsize, ttl=ttl_seconds)

    def get(self, key: str):
        return self._cache.get(key)

    def set(self, key: str, value) -> None:
        self._cache[key] = value
