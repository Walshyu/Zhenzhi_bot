"""User-facing slash commands: /start /help /add /search /browse /mine."""

from __future__ import annotations

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.error import BadRequest, Forbidden
from telegram.ext import Application, CommandHandler, ContextTypes

from zhenzhi_bot.constants import (
    HELP_TEXT,
    SEARCH_EMPTY,
    SEARCH_NO_QUERY,
    SUBMISSION_ACCEPTED,
    SUBMISSION_BAD_USERNAME,
    SUBMISSION_BOT_NOT_ACCEPTED,
    SUBMISSION_DUPLICATE,
    SUBMISSION_RATE_LIMIT,
    SUBMISSION_TOO_SMALL,
    SUBMISSION_USER_BANNED,
    WELCOME_TEXT,
    ChatType,
)
from zhenzhi_bot.db.session import session_scope
from zhenzhi_bot.handlers._common import settings_from
from zhenzhi_bot.services.registry import (
    ChatFetcher,
    FetchedChat,
    SubmissionRejection,
    get_or_create_user,
    submit_chat,
)
from zhenzhi_bot.services.search import search_chats
from zhenzhi_bot.utils.formatting import escape_markdown_v2, format_chat_card
from zhenzhi_bot.utils.ratelimit import TokenBucketLimiter

logger = logging.getLogger(__name__)


class TelegramBotFetcher:
    """ChatFetcher implementation that calls ``Bot.get_chat``."""

    def __init__(self, bot: object) -> None:
        self._bot = bot

    async def fetch(self, username: str) -> FetchedChat | None:
        try:
            chat = await self._bot.get_chat(f"@{username}")  # type: ignore[attr-defined]
        except (BadRequest, Forbidden) as exc:
            logger.info("get_chat(@%s) failed: %s", username, exc)
            return None

        try:
            count = await self._bot.get_chat_member_count(chat.id)  # type: ignore[attr-defined]
        except (BadRequest, Forbidden):
            count = None

        return FetchedChat(
            tg_chat_id=chat.id,
            username=chat.username,
            title=chat.title or chat.username or str(chat.id),
            description=chat.description,
            chat_type=ChatType(chat.type),
            member_count=count,
        )


def _get_limiter(context: ContextTypes.DEFAULT_TYPE, key: str) -> TokenBucketLimiter:
    limiter = context.application.bot_data.get(key)
    if limiter is None:
        settings = settings_from(context)
        if key == "limiter_add":
            limiter = TokenBucketLimiter(rate=settings.rate_limit_per_hour, per=3600)
        elif key == "limiter_search":
            limiter = TokenBucketLimiter(rate=30, per=60)
        else:
            raise ValueError(f"Unknown limiter key: {key}")
        context.application.bot_data[key] = limiter
    assert isinstance(limiter, TokenBucketLimiter)
    return limiter


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message is None:
        return
    await update.effective_message.reply_text(WELCOME_TEXT, parse_mode=ParseMode.MARKDOWN_V2)


async def help_(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message is None:
        return
    await update.effective_message.reply_text(HELP_TEXT, parse_mode=ParseMode.MARKDOWN_V2)


async def add(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    if msg is None or user is None:
        return

    if not context.args:
        await msg.reply_text("用法:`/add @channel_name`", parse_mode=ParseMode.MARKDOWN_V2)
        return

    settings = settings_from(context)
    limiter = _get_limiter(context, "limiter_add")
    if not limiter.allow(user.id):
        await msg.reply_text(SUBMISSION_RATE_LIMIT.format(n=settings.rate_limit_per_hour))
        return

    raw = context.args[0]
    fetcher: ChatFetcher = TelegramBotFetcher(context.bot)
    async with session_scope() as session:
        submitter = await get_or_create_user(
            session,
            tg_user_id=user.id,
            username=user.username,
            first_name=user.first_name,
        )
        result = await submit_chat(
            session,
            raw_username=raw,
            submitter=submitter,
            fetcher=fetcher,
            min_members=settings.min_members,
            auto_approve=settings.auto_approve,
        )

    if isinstance(result, SubmissionRejection):
        await _reply_rejection(update, result, settings.min_members)
        return

    await msg.reply_text(SUBMISSION_ACCEPTED)

    # Notify OWNER with inline moderation buttons (skip if AUTO_APPROVE)
    if not settings.auto_approve:
        await _notify_owner_of_submission(
            context,
            settings.owner_id,
            chat_id=result.id,
            title=result.title,
            username=result.username,
        )


async def _reply_rejection(update: Update, reason: SubmissionRejection, min_members: int) -> None:
    msg = update.effective_message
    if msg is None:
        return
    text = {
        SubmissionRejection.BAD_USERNAME: SUBMISSION_BAD_USERNAME,
        SubmissionRejection.DUPLICATE: SUBMISSION_DUPLICATE,
        SubmissionRejection.TOO_SMALL: SUBMISSION_TOO_SMALL.format(min_members=min_members),
        SubmissionRejection.BOT_NOT_ACCEPTED: SUBMISSION_BOT_NOT_ACCEPTED,
        SubmissionRejection.INVALID_CHAT_TYPE: "⚠️ 未找到该频道/群组或类型不支持。",
        SubmissionRejection.USER_BANNED: SUBMISSION_USER_BANNED,
    }[reason]
    await msg.reply_text(text, parse_mode=ParseMode.MARKDOWN_V2)


async def _notify_owner_of_submission(
    context: ContextTypes.DEFAULT_TYPE,
    owner_id: int,
    *,
    chat_id: int,
    title: str,
    username: str | None,
) -> None:
    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("✅ 批准", callback_data=f"mod:approve:{chat_id}"),
                InlineKeyboardButton("❌ 拒绝", callback_data=f"mod:reject:{chat_id}"),
            ]
        ]
    )
    text = (
        f"📩 新的待审提交\n\n"
        f"*{escape_markdown_v2(title)}*\n"
        f"@{escape_markdown_v2(username or '-')} · chat\\_id={chat_id}"
    )
    try:
        await context.bot.send_message(
            chat_id=owner_id,
            text=text,
            parse_mode=ParseMode.MARKDOWN_V2,
            reply_markup=keyboard,
        )
    except (BadRequest, Forbidden) as exc:
        logger.warning("Could not DM owner %s: %s", owner_id, exc)


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    if msg is None or user is None:
        return

    if not context.args:
        await msg.reply_text(SEARCH_NO_QUERY, parse_mode=ParseMode.MARKDOWN_V2)
        return

    limiter = _get_limiter(context, "limiter_search")
    if not limiter.allow(user.id):
        await msg.reply_text("⚠️ 搜索过于频繁,请稍后再试。")
        return

    settings = settings_from(context)
    query = " ".join(context.args)
    async with session_scope() as session:
        results = await search_chats(session, query, limit=settings.search_page_size, offset=0)

    if not results:
        await msg.reply_text(SEARCH_EMPTY)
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
    buttons = []
    if len(results) == settings.search_page_size:
        buttons.append(
            InlineKeyboardButton(
                "下一页 ▶", callback_data=f"search:{query}:{settings.search_page_size}"
            )
        )
    await msg.reply_text(
        body,
        parse_mode=ParseMode.MARKDOWN_V2,
        reply_markup=InlineKeyboardMarkup([buttons]) if buttons else None,
        disable_web_page_preview=True,
    )


async def browse(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # MVP placeholder — tag browsing will enumerate top-N tags when tag data exists.
    if update.effective_message is None:
        return
    await update.effective_message.reply_text("📚 浏览功能开发中,当前请使用 /search 关键词。")


async def mine(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    if msg is None or user is None:
        return

    from sqlalchemy import select

    from zhenzhi_bot.db.models import Chat

    async with session_scope() as session:
        stmt = (
            select(Chat)
            .where(Chat.submitter_user_id == user.id)
            .order_by(Chat.created_at.desc())
            .limit(20)
        )
        rows = list((await session.execute(stmt)).scalars().all())

    if not rows:
        await msg.reply_text("你还没有提交过任何频道。使用 `/add @channel` 开始。")
        return

    lines = [f"• @{escape_markdown_v2(c.username or '-')} — _{c.status.value}_" for c in rows]
    await msg.reply_text(
        "*我的提交*\n\n" + "\n".join(lines),
        parse_mode=ParseMode.MARKDOWN_V2,
    )


def register(app: Application) -> None:  # type: ignore[type-arg]
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("submit", add))
    app.add_handler(CommandHandler("search", search))
    app.add_handler(CommandHandler("browse", browse))
    app.add_handler(CommandHandler("mine", mine))
