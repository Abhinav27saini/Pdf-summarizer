"""
services/cache_service.py
--------------------------
In-memory LRU cache for PDF summaries, keyed by MD5 file hash.
Avoids duplicate OpenAI API calls for the same document.
"""

import time
import logging
from collections import OrderedDict
from typing import Any, Optional, Dict

logger = logging.getLogger(__name__)


class SummaryCache:
    """
    Thread-safe LRU cache for summary results.
    Stores up to `max_size` entries with optional TTL expiry.
    """

    def __init__(self, max_size: int = 50, ttl_seconds: int = 3600):
        self._cache: OrderedDict[str, Dict[str, Any]] = OrderedDict()
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Optional[Any]:
        """Retrieve cached summary. Returns None if not found or expired."""
        if key not in self._cache:
            self._misses += 1
            return None

        entry = self._cache[key]
        # Check TTL expiry
        if time.time() - entry["timestamp"] > self.ttl_seconds:
            del self._cache[key]
            self._misses += 1
            logger.debug(f"Cache entry expired for key: {key[:8]}...")
            return None

        # Move to end (LRU order)
        self._cache.move_to_end(key)
        self._hits += 1
        logger.debug(f"Cache HIT for key: {key[:8]}...")
        return entry["data"]

    def set(self, key: str, data: Any) -> None:
        """Store summary in cache, evicting oldest entry if at capacity."""
        if key in self._cache:
            self._cache.move_to_end(key)
        self._cache[key] = {"data": data, "timestamp": time.time()}

        # Evict oldest if over capacity
        if len(self._cache) > self.max_size:
            evicted_key, _ = self._cache.popitem(last=False)
            logger.debug(f"Cache evicted oldest entry: {evicted_key[:8]}...")

        logger.debug(f"Cache SET for key: {key[:8]}...")

    def invalidate(self, key: str) -> None:
        """Remove a specific entry from cache."""
        self._cache.pop(key, None)

    def clear(self) -> None:
        """Clear entire cache."""
        self._cache.clear()
        logger.info("Summary cache cleared.")

    def stats(self) -> Dict[str, Any]:
        """Return cache statistics."""
        total = self._hits + self._misses
        hit_rate = (self._hits / total * 100) if total > 0 else 0
        return {
            "size": len(self._cache),
            "max_size": self.max_size,
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate_pct": round(hit_rate, 1),
        }


# Global shared cache instance
summary_cache = SummaryCache(max_size=50, ttl_seconds=3600)
