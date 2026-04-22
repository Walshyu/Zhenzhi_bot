"""Moderation service — approve / reject submissions."""

from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from zhenzhi_bot.constants import SubmissionAction, SubmissionStatus
from zhenzhi_bot.db.models import Chat, SubmissionLog

logger = logging.getLogger(__name__)


async def approve(session: AsyncSession, chat_id: int, *, actor_user_id: int) -> Chat | None:
    chat = await session.get(Chat, chat_id)
    if chat is None or chat.status == SubmissionStatus.APPROVED:
        return chat
    chat.status = SubmissionStatus.APPROVED
    session.add(
        SubmissionLog(chat_id=chat_id, action=SubmissionAction.APPROVE, actor_user_id=actor_user_id)
    )
    logger.info("Chat %s approved by %s", chat_id, actor_user_id)
    return chat


async def reject(
    session: AsyncSession,
    chat_id: int,
    *,
    actor_user_id: int,
    reason: str | None = None,
) -> Chat | None:
    chat = await session.get(Chat, chat_id)
    if chat is None:
        return None
    chat.status = SubmissionStatus.REJECTED
    session.add(
        SubmissionLog(
            chat_id=chat_id,
            action=SubmissionAction.REJECT,
            actor_user_id=actor_user_id,
            reason=reason,
        )
    )
    logger.info("Chat %s rejected by %s: %s", chat_id, actor_user_id, reason)
    return chat


async def list_pending(session: AsyncSession, *, limit: int = 20) -> list[Chat]:
    stmt = (
        select(Chat)
        .where(Chat.status == SubmissionStatus.PENDING)
        .order_by(Chat.created_at.asc())
        .limit(limit)
    )
    return list((await session.execute(stmt)).scalars().all())
