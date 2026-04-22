"""Registry service — handles submission of new chats to the directory."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from zhenzhi_bot.constants import (
    USERNAME_REGEX,
    ChatType,
    SubmissionAction,
    SubmissionStatus,
)
from zhenzhi_bot.db.models import Chat, SubmissionLog, User

logger = logging.getLogger(__name__)
_USERNAME_RE = re.compile(USERNAME_REGEX)


class SubmissionRejection(StrEnum):
    BAD_USERNAME = "bad_username"
    TOO_SMALL = "too_small"
    DUPLICATE = "duplicate"
    BOT_NOT_ACCEPTED = "bot_not_accepted"
    INVALID_CHAT_TYPE = "invalid_chat_type"
    USER_BANNED = "user_banned"


@dataclass(frozen=True)
class FetchedChat:
    """Minimal shape extracted from ``telegram.Chat`` needed by this service."""

    tg_chat_id: int
    username: str | None
    title: str
    description: str | None
    chat_type: ChatType
    member_count: int | None


class ChatFetcher(Protocol):
    """Abstracts away `telegram.Bot.get_chat` so we can test without the network."""

    async def fetch(self, username: str) -> FetchedChat | None: ...


def normalise_username(raw: str) -> str | None:
    """Strip leading `@` and whitespace; validate against USERNAME_REGEX."""
    cleaned = raw.strip().lstrip("@")
    return cleaned if _USERNAME_RE.match(cleaned) else None


async def get_or_create_user(
    session: AsyncSession,
    *,
    tg_user_id: int,
    username: str | None,
    first_name: str | None,
) -> User:
    user = (
        await session.execute(select(User).where(User.tg_user_id == tg_user_id))
    ).scalar_one_or_none()
    if user is None:
        user = User(tg_user_id=tg_user_id, username=username, first_name=first_name)
        session.add(user)
        await session.flush()
    return user


async def submit_chat(
    session: AsyncSession,
    *,
    raw_username: str,
    submitter: User,
    fetcher: ChatFetcher,
    min_members: int,
    auto_approve: bool = False,
) -> Chat | SubmissionRejection:
    """Validate and persist a user submission.

    Returns the created ``Chat`` on success, or a ``SubmissionRejection`` reason on failure.
    """
    if submitter.is_banned:
        return SubmissionRejection.USER_BANNED

    username = normalise_username(raw_username)
    if username is None:
        return SubmissionRejection.BAD_USERNAME

    existing = (
        await session.execute(select(Chat).where(Chat.username == username))
    ).scalar_one_or_none()
    if existing is not None:
        return SubmissionRejection.DUPLICATE

    fetched = await fetcher.fetch(username)
    if fetched is None:
        # Treat as invalid type — the fetcher normally raises; None means "not found".
        return SubmissionRejection.INVALID_CHAT_TYPE

    if fetched.chat_type == ChatType.BOT:
        return SubmissionRejection.BOT_NOT_ACCEPTED

    if fetched.chat_type not in {ChatType.CHANNEL, ChatType.GROUP, ChatType.SUPERGROUP}:
        return SubmissionRejection.INVALID_CHAT_TYPE

    if fetched.member_count is not None and fetched.member_count < min_members:
        return SubmissionRejection.TOO_SMALL

    chat = Chat(
        tg_chat_id=fetched.tg_chat_id,
        username=fetched.username or username,
        title=fetched.title,
        description=fetched.description,
        chat_type=fetched.chat_type,
        member_count=fetched.member_count,
        submitter_user_id=submitter.tg_user_id,
        status=SubmissionStatus.APPROVED if auto_approve else SubmissionStatus.PENDING,
        search_blob=_build_search_blob(fetched),
    )
    session.add(chat)
    await session.flush()

    session.add(
        SubmissionLog(
            chat_id=chat.id,
            action=SubmissionAction.SUBMIT,
            actor_user_id=submitter.tg_user_id,
        )
    )
    submitter.submission_count += 1
    logger.info(
        "Submission accepted user=%s username=%s status=%s",
        submitter.tg_user_id,
        chat.username,
        chat.status.value,
    )
    return chat


def _build_search_blob(f: FetchedChat) -> str:
    parts = [f.title or "", f.username or "", f.description or ""]
    return " ".join(p.strip().lower() for p in parts if p)
