"""Global error handler."""

from __future__ import annotations

import contextlib
import html
import logging
import traceback

from telegram import Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, Forbidden
from telegram.ext import Application, ContextTypes

from zhenzhi_bot.handlers._common import settings_from

logger = logging.getLogger(__name__)


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Unhandled exception", exc_info=context.error)

    if not isinstance(update, Update):
        return

    # Tell user something broke (without leaking internals)
    msg = update.effective_message
    if msg is not None:
        with contextlib.suppress(BadRequest, Forbidden):
            await msg.reply_text("😵 出了点问题,请稍后再试。")

    # Notify OWNER with a compact traceback
    try:
        settings = settings_from(context)
    except RuntimeError:
        return

    err = context.error
    if err is None:
        return
    tb = "".join(traceback.format_exception(None, err, err.__traceback__))[-2000:]
    text = f"<b>Error</b>\n\n<code>{html.escape(tb)}</code>"
    try:
        await context.bot.send_message(
            chat_id=settings.owner_id, text=text, parse_mode=ParseMode.HTML
        )
    except (BadRequest, Forbidden):
        logger.warning("Could not DM error to owner %s", settings.owner_id)


def register(app: Application) -> None:  # type: ignore[type-arg]
    app.add_error_handler(on_error)
