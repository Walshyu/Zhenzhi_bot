"""Settings loading / validation."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from zhenzhi_bot.config import Settings, get_settings


def test_missing_bot_token_raises(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    monkeypatch.delenv("OWNER_ID", raising=False)
    with pytest.raises(ValidationError):
        Settings()  # type: ignore[call-arg]


def test_defaults_applied(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("BOT_TOKEN", "123:ABC")
    monkeypatch.setenv("OWNER_ID", "42")
    s = Settings()  # type: ignore[call-arg]
    assert s.bot_token.get_secret_value() == "123:ABC"
    assert s.owner_id == 42
    assert s.min_members == 50
    assert s.search_page_size == 5
    assert s.env == "prod"


def test_get_settings_is_cached(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("BOT_TOKEN", "123:ABC")
    monkeypatch.setenv("OWNER_ID", "42")
    get_settings.cache_clear()
    a = get_settings()
    b = get_settings()
    assert a is b
