"""CallbackQueryHandler: pagination + owner moderation buttons."""

from __future__ import annotations

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Message, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CallbackQueryHandler, ContextTypes

from zhenzhi_bot.db.session import session_scope
from zhenzhi_bot.handlers._common import settings_from
from zhenzhi_bot.services.moderation import approve, reject
from zhenzhi_bot.services.search import search_chats
from zhenzhi_bot.utils.formatting import format_chat_card

logger = logging.getLogger(__name__)


async def on_search_page(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cq = update.callback_query
    if cq is None or cq.data is None:
        return
    await cq.answer()

    try:
        _, query, offset_str = cq.data.split(":", 2)
        offset = int(offset_str)
    except ValueError:
        logger.warning("malformed search callback: %r", cq.data)
        return

    settings = settings_from(context)
    async with session_scope() as session:
        results = await search_chats(session, query, limit=settings.search_page_size, offset=offset)

    if not results:
        if isinstance(cq.message, Message):
            await cq.message.reply_text("🔍 没有更多结果了。")
        return

    body = "\n\n".join(
        format_chat_card(
            title=r.title,
            username=r.username,
            member_count=r.member_count,
            description=r.description,
            tags=list(r.tags),
        )
        for r in results
    )
    nav: list[InlineKeyboardButton] = []
    if offset >= settings.search_page_size:
        nav.append(
            InlineKeyboardButton(
                "◀ 上一页",
                callback_data=f"search:{query}:{offset - settings.search_page_size}",
            )
        )
    if len(results) == settings.search_page_size:
        nav.append(
            InlineKeyboardButton(
                "下一页 ▶",
                callback_data=f"search:{query}:{offset + settings.search_page_size}",
            )
        )

    if isinstance(cq.message, Message):
        await cq.message.edit_text(
            body,
            parse_mode=ParseMode.MARKDOWN_V2,
            reply_markup=InlineKeyboardMarkup([nav]) if nav else None,
            disable_web_page_preview=True,
        )


async def on_moderation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cq = update.callback_query
    user = update.effective_user
    if cq is None or cq.data is None or user is None:
        return

    settings = settings_from(context)
    if user.id != settings.owner_id:
        await cq.answer("⛔ 无权限", show_alert=True)
        return

    try:
        _, action, chat_id_str = cq.data.split(":", 2)
        chat_id = int(chat_id_str)
    except ValueError:
        logger.warning("malformed moderation callback: %r", cq.data)
        await cq.answer("数据异常", show_alert=True)
        return

    async with session_scope() as session:
        if action == "approve":
            chat = await approve(session, chat_id, actor_user_id=user.id)
            verb = "已批准 ✅"
        elif action == "reject":
            chat = await reject(session, chat_id, actor_user_id=user.id)
            verb = "已拒绝 ❌"
        else:
            await cq.answer("未知操作", show_alert=True)
            return

    await cq.answer(verb)
    if isinstance(cq.message, Message) and chat is not None:
        await cq.message.edit_text(f"{cq.message.text}\n\n— {verb}", reply_markup=None)


def register(app: Application) -> None:  # type: ignore[type-arg]
    app.add_handler(CallbackQueryHandler(on_search_page, pattern=r"^search:"))
    app.add_handler(CallbackQueryHandler(on_moderation, pattern=r"^mod:(approve|reject):\d+$"))
