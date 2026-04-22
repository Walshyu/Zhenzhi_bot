"""Owner-only admin commands."""

from __future__ import annotations

import logging

from sqlalchemy import func, select
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes

from zhenzhi_bot.constants import SubmissionStatus
from zhenzhi_bot.db.models import Chat, User
from zhenzhi_bot.db.session import session_scope
from zhenzhi_bot.handlers._common import owner_only
from zhenzhi_bot.services.moderation import approve, list_pending, reject
from zhenzhi_bot.utils.formatting import escape_markdown_v2

logger = logging.getLogger(__name__)


@owner_only
async def approve_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    if msg is None or user is None or not context.args:
        if msg:
            await msg.reply_text("用法:/approve <chat_id>")
        return
    try:
        chat_id = int(context.args[0])
    except ValueError:
        await msg.reply_text("chat_id 必须是数字")
        return

    async with session_scope() as session:
        chat = await approve(session, chat_id, actor_user_id=user.id)

    await msg.reply_text(f"✅ 已批准 chat_id={chat_id}" if chat else f"未找到 chat_id={chat_id}")


@owner_only
async def reject_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    if msg is None or user is None or not context.args:
        if msg:
            await msg.reply_text("用法:/reject <chat_id> [原因]")
        return
    try:
        chat_id = int(context.args[0])
    except ValueError:
        await msg.reply_text("chat_id 必须是数字")
        return
    reason = " ".join(context.args[1:]) if len(context.args) > 1 else None

    async with session_scope() as session:
        chat = await reject(session, chat_id, actor_user_id=user.id, reason=reason)

    await msg.reply_text(f"❌ 已拒绝 chat_id={chat_id}" if chat else f"未找到 chat_id={chat_id}")


@owner_only
async def pending_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if msg is None:
        return
    async with session_scope() as session:
        pending = await list_pending(session, limit=20)
    if not pending:
        await msg.reply_text("🟢 没有待审提交。")
        return

    lines = [
        f"• `{c.id}` @{escape_markdown_v2(c.username or '-')} — {escape_markdown_v2(c.title)}"
        for c in pending
    ]
    await msg.reply_text(
        "*待审队列:*\n\n" + "\n".join(lines),
        parse_mode=ParseMode.MARKDOWN_V2,
    )


@owner_only
async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if msg is None:
        return
    async with session_scope() as session:
        totals = {
            row[0]: row[1]
            for row in (
                await session.execute(select(Chat.status, func.count()).group_by(Chat.status))
            ).all()
        }
        user_count = (await session.execute(select(func.count()).select_from(User))).scalar_one()
        banned_count = (
            await session.execute(
                select(func.count()).select_from(User).where(User.is_banned.is_(True))
            )
        ).scalar_one()

    text = (
        "📊 *Stats*\n\n"
        f"• Approved: `{totals.get(SubmissionStatus.APPROVED, 0)}`\n"
        f"• Pending:  `{totals.get(SubmissionStatus.PENDING, 0)}`\n"
        f"• Rejected: `{totals.get(SubmissionStatus.REJECTED, 0)}`\n"
        f"• Users:    `{user_count}`\n"
        f"• Banned:   `{banned_count}`"
    )
    await msg.reply_text(text, parse_mode=ParseMode.MARKDOWN_V2)


async def _toggle_ban(update: Update, context: ContextTypes.DEFAULT_TYPE, *, banned: bool) -> None:
    msg = update.effective_message
    if msg is None or not context.args:
        if msg:
            await msg.reply_text("用法:/ban <user_id> 或 /unban <user_id>")
        return
    try:
        target_id = int(context.args[0])
    except ValueError:
        await msg.reply_text("user_id 必须是数字")
        return
    async with session_scope() as session:
        user = (
            await session.execute(select(User).where(User.tg_user_id == target_id))
        ).scalar_one_or_none()
        if user is None:
            user = User(tg_user_id=target_id, is_banned=banned)
            session.add(user)
        else:
            user.is_banned = banned
    await msg.reply_text(f"{'🚫 已封禁' if banned else '✅ 已解封'} user_id={target_id}")


@owner_only
async def ban_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _toggle_ban(update, context, banned=True)


@owner_only
async def unban_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _toggle_ban(update, context, banned=False)


@owner_only
async def reindex_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if msg is None:
        return
    async with session_scope() as session:
        rows = list((await session.execute(select(Chat))).scalars().all())
        for c in rows:
            c.search_blob = " ".join(
                p.strip().lower()
                for p in (c.title or "", c.username or "", c.description or "")
                if p
            )
    await msg.reply_text(f"🔧 已重建 {len(rows)} 条记录的搜索索引。")


def register(app: Application) -> None:  # type: ignore[type-arg]
    app.add_handler(CommandHandler("approve", approve_cmd))
    app.add_handler(CommandHandler("reject", reject_cmd))
    app.add_handler(CommandHandler("pending", pending_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CommandHandler("ban", ban_cmd))
    app.add_handler(CommandHandler("unban", unban_cmd))
    app.add_handler(CommandHandler("reindex", reindex_cmd))
