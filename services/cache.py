"""
Lightweight in-memory TTL cache using cachetools.
No external dependencies (Redis, etc.) - Heroku Basic compatible.
"""
import os
from typing import Callable, Any, Optional
from cachetools import TTLCache
import logging

logger = logging.getLogger(__name__)

# Configuration from environment
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "900"))  # 15 min default
CACHE_MAX_SIZE = int(os.getenv("CACHE_MAX_SIZE", "128"))

# Global in-memory cache
_cache = TTLCache(maxsize=CACHE_MAX_SIZE, ttl=CACHE_TTL_SECONDS)


def get_or_set(key: str, fn: Callable[[], Any], ttl: Optional[int] = None) -> tuple[Any, bool]:
    """
    Retrieve from cache or compute and store.
    
    Args:
        key: Cache key
        fn: Function to call if cache miss
        ttl: Optional TTL override (uses global default if None)
    
    Returns:
        (value, was_cached) tuple
    """
    if key in _cache:
        logger.info(f"Cache HIT: {key}")
        return _cache[key], True
    
    logger.info(f"Cache MISS: {key}")
    value = fn()
    _cache[key] = value
    return value, False


def clear_cache():
    """Clear all cached entries."""
    _cache.clear()
    logger.info("Cache cleared")


def get_cache_info() -> dict:
    """Return cache statistics."""
    return {
        "size": len(_cache),
        "max_size": CACHE_MAX_SIZE,
        "ttl_seconds": CACHE_TTL_SECONDS
    }
