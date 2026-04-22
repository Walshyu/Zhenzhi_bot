"""BOT_TOKEN redaction filter."""

from __future__ import annotations

import logging

from zhenzhi_bot.utils.logging import TokenRedactingFilter


def test_redacts_verbatim_token():
    token = "123456:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef"
    rec = logging.LogRecord(
        name="t",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg=f"calling api with token {token}",
        args=(),
        exc_info=None,
    )
    f = TokenRedactingFilter(token)
    assert f.filter(rec) is True
    assert token not in rec.getMessage()
    assert "***REDACTED***" in rec.getMessage()


def test_redacts_url_pattern_even_without_verbatim_token():
    f = TokenRedactingFilter("unused_token_placeholder")
    rec = logging.LogRecord(
        name="t",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="GET https://api.telegram.org/bot987654:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/sendMessage",
        args=(),
        exc_info=None,
    )
    f.filter(rec)
    assert "987654" not in rec.getMessage()


def test_redacts_args():
    token = "tok_123456_ABCDEFGHIJKLMNOPQRSTUV"
    f = TokenRedactingFilter(token)
    rec = logging.LogRecord(
        name="t",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="token=%s other=%s",
        args=(token, "safe"),
        exc_info=None,
    )
    f.filter(rec)
    out = rec.getMessage()
    assert token not in out
    assert "safe" in out
