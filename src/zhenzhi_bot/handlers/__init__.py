"""Handler registration."""

from __future__ import annotations

from telegram.ext import Application

from zhenzhi_bot.handlers import admin, callbacks, commands, errors, inline


def register_handlers(app: Application) -> None:  # type: ignore[type-arg]
    commands.register(app)
    inline.register(app)
    callbacks.register(app)
    admin.register(app)
    errors.register(app)


__all__ = ["register_handlers"]
