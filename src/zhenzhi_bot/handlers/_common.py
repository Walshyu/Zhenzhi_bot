"""Shared helpers used across handler modules."""

from __future__ import annotations

from collections.abc import Callable, Coroutine
from functools import wraps
from typing import Any

from telegram import Update
from telegram.ext import ContextTypes

from zhenzhi_bot.config import Settings
from zhenzhi_bot.constants import NOT_AUTHORIZED

HandlerCallback = Callable[[Update, Any], Coroutine[Any, Any, Any]]


def settings_from(context: ContextTypes.DEFAULT_TYPE) -> Settings:
    """Extract the Settings object stashed by build_application()."""
    settings = context.application.bot_data.get("settings")
    if not isinstance(settings, Settings):
        raise RuntimeError("Settings not found in bot_data")
    return settings


def owner_only(func: HandlerCallback) -> HandlerCallback:
    """Decorator: silently ignore calls from non-owner users for admin commands."""

    @wraps(func)
    async def wrapper(update: Update, context: Any) -> Any:
        settings = settings_from(context)
        user = update.effective_user
        if user is None or user.id != settings.owner_id:
            if update.effective_message is not None:
                await update.effective_message.reply_text(NOT_AUTHORIZED)
            return None
        return await func(update, context)

    return wrapper
