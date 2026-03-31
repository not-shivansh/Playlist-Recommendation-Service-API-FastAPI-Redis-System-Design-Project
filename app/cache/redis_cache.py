"""
Cache-Aside implementation using fakeredis (drop-in for real Redis).

Pattern:
  READ  → check cache → if miss, read DB, then populate cache
  WRITE → write to DB, then invalidate cache
"""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

import fakeredis
import redis

from app.config import CACHE_TTL_SECONDS, REDIS_URL, USE_FAKE_REDIS

logger = logging.getLogger("cache")


class CacheManager:
    """Thin wrapper around a Redis-compatible client."""

    def __init__(self) -> None:
        if USE_FAKE_REDIS:
            self._client: redis.Redis = fakeredis.FakeRedis(decode_responses=True)
            logger.info("Using fakeredis (in-process) for caching")
        else:
            self._client = redis.Redis.from_url(REDIS_URL, decode_responses=True)
            logger.info("Connected to Redis at %s", REDIS_URL)

        self._ttl = CACHE_TTL_SECONDS

    # -- Public API ----------------------------------------------------------

    def get(self, key: str) -> Optional[Any]:
        """Return cached value or None on miss."""
        raw = self._client.get(key)
        if raw is None:
            logger.debug("CACHE MISS  key=%s", key)
            return None
        logger.debug("CACHE HIT   key=%s", key)
        return json.loads(raw)

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Write value to cache with TTL."""
        self._client.setex(key, ttl or self._ttl, json.dumps(value))
        logger.debug("CACHE SET   key=%s ttl=%s", key, ttl or self._ttl)

    def invalidate(self, key: str) -> None:
        """Remove a key from cache."""
        self._client.delete(key)
        logger.debug("CACHE DEL   key=%s", key)

    def flush(self) -> None:
        """Clear all cached data (useful for testing)."""
        self._client.flushall()
        logger.debug("CACHE FLUSH")
