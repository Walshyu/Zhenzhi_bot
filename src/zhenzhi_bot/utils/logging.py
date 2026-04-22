"""Logging configuration with BOT_TOKEN redaction."""

from __future__ import annotations

import contextlib
import logging
import re
import sys


class TokenRedactingFilter(logging.Filter):
    """Filter that masks the bot token wherever it appears in log messages."""

    def __init__(self, token: str) -> None:
        super().__init__()
        self._token = token
        # Matches the token verbatim, or the `/bot<token>/` url fragment used by python-telegram-bot.
        self._patterns = [
            re.compile(re.escape(token)),
            re.compile(r"/bot\d+:[A-Za-z0-9_-]{30,}/"),
        ]

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = self._redact(record.msg)
        if record.args:
            with contextlib.suppress(Exception):
                record.args = tuple(
                    self._redact(a) if isinstance(a, str) else a for a in record.args
                )
        return True

    def _redact(self, text: str) -> str:
        for p in self._patterns:
            text = p.sub("***REDACTED***", text)
        return text


def configure_logging(level: str, bot_token: str | None = None) -> None:
    """Configure root logger with console output and optional token redaction."""
    root = logging.getLogger()
    for handler in list(root.handlers):
        root.removeHandler(handler)

    handler = logging.StreamHandler(stream=sys.stderr)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S%z",
        )
    )
    if bot_token:
        handler.addFilter(TokenRedactingFilter(bot_token))
    root.addHandler(handler)

    try:
        root.setLevel(level.upper())
    except ValueError:
        root.setLevel(logging.INFO)

    # Quiet noisy third-party libs
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram.ext.Application").setLevel(logging.INFO)
