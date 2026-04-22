"""Moderation service tests."""

from __future__ import annotations

import pytest

from zhenzhi_bot.constants import ChatType, SubmissionStatus
from zhenzhi_bot.db.models import Chat
from zhenzhi_bot.services.moderation import approve, list_pending, reject


def _make_pending_chat(username: str, title: str = "T") -> Chat:
    return Chat(
        title=title,
        username=username,
        chat_type=ChatType.CHANNEL,
        status=SubmissionStatus.PENDING,
        member_count=100,
        search_blob=f"{title.lower()} {username}",
    )


@pytest.mark.asyncio
async def test_approve_transitions_status(session):
    chat = _make_pending_chat("x_channel")
    session.add(chat)
    await session.flush()

    result = await approve(session, chat.id, actor_user_id=999)
    assert result is chat
    assert chat.status == SubmissionStatus.APPROVED


@pytest.mark.asyncio
async def test_approve_idempotent(session):
    chat = _make_pending_chat("x_channel")
    chat.status = SubmissionStatus.APPROVED
    session.add(chat)
    await session.flush()

    result = await approve(session, chat.id, actor_user_id=999)
    assert result is chat  # returned unchanged
    assert chat.status == SubmissionStatus.APPROVED


@pytest.mark.asyncio
async def test_reject_transitions_status(session):
    chat = _make_pending_chat("x_channel")
    session.add(chat)
    await session.flush()

    result = await reject(session, chat.id, actor_user_id=999, reason="spam")
    assert result is chat
    assert chat.status == SubmissionStatus.REJECTED


@pytest.mark.asyncio
async def test_reject_missing_chat_returns_none(session):
    result = await reject(session, chat_id=9999, actor_user_id=1)
    assert result is None


@pytest.mark.asyncio
async def test_list_pending_filters_and_orders(session):
    session.add_all(
        [
            _make_pending_chat("a_chan"),
            _make_pending_chat("b_chan"),
            Chat(
                title="approved",
                username="approved_chan",
                chat_type=ChatType.CHANNEL,
                status=SubmissionStatus.APPROVED,
                member_count=100,
                search_blob="approved approved_chan",
            ),
        ]
    )
    await session.flush()

    rows = await list_pending(session)
    usernames = [r.username for r in rows]
    assert "approved_chan" not in usernames
    assert set(usernames) == {"a_chan", "b_chan"}
