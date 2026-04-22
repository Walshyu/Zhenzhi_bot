"""Application factory: wires handlers onto a telegram.ext.Application."""

from __future__ import annotations

import logging

from telegram.ext import AIORateLimiter, Application, ApplicationBuilder

from zhenzhi_bot.config import Settings
from zhenzhi_bot.db.init import init_db
from zhenzhi_bot.handlers import register_handlers

logger = logging.getLogger(__name__)


def build_application(settings: Settings) -> Application:  # type: ignore[type-arg]
    """Build a configured python-telegram-bot Application.

    Returns an Application that has not yet been started. Caller is responsible
    for running it (typically via run_polling()).
    """
    app: Application = (  # type: ignore[type-arg]
        ApplicationBuilder()
        .token(settings.bot_token.get_secret_value())
        .rate_limiter(AIORateLimiter())
        .build()
    )
    app.bot_data["settings"] = settings
    register_handlers(app)
    logger.info("Application built (env=%s)", settings.env)
    return app


async def post_init(app: Application) -> None:  # type: ignore[type-arg]
    """Lifecycle hook: run DB schema creation after Application is initialised."""
    settings: Settings = app.bot_data["settings"]
    await init_db(settings.database_url)
    logger.info("Database initialised")
