"""In-memory per-key token bucket limiter.

Good enough for a single-container MVP. For multi-instance deployments,
swap this out for a Redis-backed limiter (e.g. ``limits`` + ``aioredis``).
"""

from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass
class _Bucket:
    tokens: float
    last_refill: float


class TokenBucketLimiter:
    """Refills ``rate`` tokens per ``per`` seconds, with burst = ``rate``."""

    def __init__(self, rate: int, per: float) -> None:
        if rate <= 0 or per <= 0:
            raise ValueError("rate and per must be positive")
        self._rate = rate
        self._per = per
        self._buckets: dict[int, _Bucket] = {}

    def allow(self, key: int, *, now: float | None = None) -> bool:
        """Consume one token for ``key``; return True if allowed, False otherwise."""
        t = now if now is not None else time.monotonic()
        b = self._buckets.get(key)
        if b is None:
            self._buckets[key] = _Bucket(tokens=self._rate - 1, last_refill=t)
            return True

        elapsed = t - b.last_refill
        refill = (elapsed / self._per) * self._rate
        b.tokens = min(float(self._rate), b.tokens + refill)
        b.last_refill = t

        if b.tokens >= 1:
            b.tokens -= 1
            return True
        return False

    def reset(self, key: int) -> None:
        self._buckets.pop(key, None)
