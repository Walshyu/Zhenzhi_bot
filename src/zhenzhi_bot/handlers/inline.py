"""Inline query handler — ``@zhenzhi_bot keyword``."""

from __future__ import annotations

import logging
from uuid import uuid4

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Update,
)
from telegram.constants import ParseMode
from telegram.ext import Application, ContextTypes, InlineQueryHandler

from zhenzhi_bot.db.session import session_scope
from zhenzhi_bot.handlers._common import settings_from
from zhenzhi_bot.services.search import search_chats
from zhenzhi_bot.utils.formatting import escape_markdown_v2, format_chat_card

logger = logging.getLogger(__name__)

_PAGE_SIZE = 20


async def on_inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    iq = update.inline_query
    if iq is None:
        return

    settings = settings_from(context)
    query = iq.query.strip()
    try:
        offset = int(iq.offset) if iq.offset else 0
    except ValueError:
        offset = 0

    async with session_scope() as session:
        results = await search_chats(session, query, limit=_PAGE_SIZE, offset=offset)

    articles = [
        InlineQueryResultArticle(
            id=str(uuid4()),
            title=r.title,
            description=_describe(r.username, r.member_count, r.tags),
            input_message_content=InputTextMessageContent(
                message_text=format_chat_card(
                    title=r.title,
                    username=r.username,
                    member_count=r.member_count,
                    description=r.description,
                    tags=list(r.tags),
                ),
                parse_mode=ParseMode.MARKDOWN_V2,
                disable_web_page_preview=False,
            ),
            reply_markup=_link_markup(r.username),
        )
        for r in results
    ]

    next_offset = str(offset + _PAGE_SIZE) if len(results) == _PAGE_SIZE else ""

    await iq.answer(
        articles,
        cache_time=settings.inline_cache_time,
        is_personal=False,
        next_offset=next_offset,
    )


def _describe(username: str | None, member_count: int | None, tags: tuple[str, ...]) -> str:
    parts: list[str] = []
    if username:
        parts.append(f"@{username}")
    if member_count is not None:
        parts.append(f"{member_count} 人")
    if tags:
        parts.append("·".join(tags[:3]))
    return " · ".join(parts)


def _link_markup(username: str | None) -> InlineKeyboardMarkup | None:
    if not username:
        return None
    # escape_markdown_v2 not applied to URLs themselves; button text is plain.
    _ = escape_markdown_v2  # keep import used when callers pass non-ASCII titles
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔗 打开", url=f"https://t.me/{username}")]])


def register(app: Application) -> None:  # type: ignore[type-arg]
    app.add_handler(InlineQueryHandler(on_inline_query))
