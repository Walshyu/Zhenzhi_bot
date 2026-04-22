"""Tests for the in-memory token bucket."""

from __future__ import annotations

import pytest

from zhenzhi_bot.utils.ratelimit import TokenBucketLimiter


def test_first_request_allowed():
    limiter = TokenBucketLimiter(rate=3, per=60)
    assert limiter.allow(1) is True


def test_exceeds_rate():
    limiter = TokenBucketLimiter(rate=2, per=60)
    assert limiter.allow(1, now=0.0) is True
    assert limiter.allow(1, now=0.1) is True
    assert limiter.allow(1, now=0.2) is False


def test_refill_after_time():
    limiter = TokenBucketLimiter(rate=2, per=60)
    assert limiter.allow(1, now=0.0) is True
    assert limiter.allow(1, now=0.1) is True
    assert limiter.allow(1, now=0.2) is False
    # 30s later → half-refilled → 1 token available
    assert limiter.allow(1, now=30.2) is True


def test_independent_keys():
    limiter = TokenBucketLimiter(rate=1, per=60)
    assert limiter.allow(1, now=0.0) is True
    assert limiter.allow(2, now=0.0) is True
    assert limiter.allow(1, now=0.1) is False


def test_invalid_config_rejected():
    with pytest.raises(ValueError):
        TokenBucketLimiter(rate=0, per=60)
    with pytest.raises(ValueError):
        TokenBucketLimiter(rate=1, per=0)


def test_reset():
    limiter = TokenBucketLimiter(rate=1, per=60)
    limiter.allow(1, now=0.0)
    assert limiter.allow(1, now=0.1) is False
    limiter.reset(1)
    assert limiter.allow(1, now=0.2) is True
