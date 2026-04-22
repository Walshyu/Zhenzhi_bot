"""Application settings loaded from environment / .env file."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration. See .env.example for variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    bot_token: SecretStr = Field(..., description="Telegram Bot API token from @BotFather")
    owner_id: int = Field(..., description="Admin Telegram user id")

    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/zhenzhi.db",
        description="SQLAlchemy async URL",
    )
    log_level: str = Field(default="INFO")
    auto_approve: bool = Field(default=False)
    min_members: int = Field(default=50, ge=0)
    rate_limit_per_hour: int = Field(default=5, ge=1)
    search_page_size: int = Field(default=5, ge=1, le=50)
    inline_cache_time: int = Field(default=60, ge=0)
    env: Literal["prod", "dev"] = Field(default="prod")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings singleton."""
    return Settings()
