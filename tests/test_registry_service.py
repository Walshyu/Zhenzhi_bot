"""Registry service tests — submit_chat flow."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from zhenzhi_bot.constants import ChatType, SubmissionStatus
from zhenzhi_bot.db.models import Chat
from zhenzhi_bot.services.registry import (
    FetchedChat,
    SubmissionRejection,
    get_or_create_user,
    normalise_username,
    submit_chat,
)


@dataclass
class StubFetcher:
    result: FetchedChat | None

    async def fetch(self, username: str) -> FetchedChat | None:
        return self.result


def _make_fetched(**overrides) -> FetchedChat:
    defaults: dict[str, object] = {
        "tg_chat_id": -1001234567890,
        "username": "demo_channel",
        "title": "Demo",
        "description": "demo channel",
        "chat_type": ChatType.CHANNEL,
        "member_count": 1000,
    }
    defaults.update(overrides)
    return FetchedChat(**defaults)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("@test_user", "test_user"),
        ("test_user", "test_user"),
        (" @test_user ", "test_user"),
        ("@12345", None),  # must start with letter
        ("@a", None),  # too short
        ("@abcdef!", None),  # bad char
    ],
)
def test_normalise_username(raw, expected):
    assert normalise_username(raw) == expected


@pytest.mark.asyncio
async def test_get_or_create_user_inserts_once(session):
    u1 = await get_or_create_user(session, tg_user_id=1, username="a", first_name="A")
    u2 = await get_or_create_user(session, tg_user_id=1, username="a", first_name="A")
    assert u1.id == u2.id


@pytest.mark.asyncio
async def test_submit_rejects_bad_username(session, sample_user):
    session.add(sample_user)
    await session.flush()
    fetcher = StubFetcher(result=_make_fetched())
    result = await submit_chat(
        session,
        raw_username="@bad!",
        submitter=sample_user,
        fetcher=fetcher,
        min_members=50,
    )
    assert result is SubmissionRejection.BAD_USERNAME


@pytest.mark.asyncio
async def test_submit_rejects_when_fetcher_returns_none(session, sample_user):
    session.add(sample_user)
    await session.flush()
    fetcher = StubFetcher(result=None)
    result = await submit_chat(
        session,
        raw_username="@not_exist",
        submitter=sample_user,
        fetcher=fetcher,
        min_members=50,
    )
    assert result is SubmissionRejection.INVALID_CHAT_TYPE


@pytest.mark.asyncio
async def test_submit_rejects_too_small(session, sample_user):
    session.add(sample_user)
    await session.flush()
    fetcher = StubFetcher(result=_make_fetched(member_count=10))
    result = await submit_chat(
        session,
        raw_username="@demo_channel",
        submitter=sample_user,
        fetcher=fetcher,
        min_members=50,
    )
    assert result is SubmissionRejection.TOO_SMALL


@pytest.mark.asyncio
async def test_submit_rejects_bot_type(session, sample_user):
    session.add(sample_user)
    await session.flush()
    fetcher = StubFetcher(result=_make_fetched(chat_type=ChatType.BOT))
    result = await submit_chat(
        session,
        raw_username="@demo_channel",
        submitter=sample_user,
        fetcher=fetcher,
        min_members=50,
    )
    assert result is SubmissionRejection.BOT_NOT_ACCEPTED


@pytest.mark.asyncio
async def test_submit_rejects_banned_user(session, sample_user):
    sample_user.is_banned = True
    session.add(sample_user)
    await session.flush()
    fetcher = StubFetcher(result=_make_fetched())
    result = await submit_chat(
        session,
        raw_username="@demo_channel",
        submitter=sample_user,
        fetcher=fetcher,
        min_members=50,
    )
    assert result is SubmissionRejection.USER_BANNED


@pytest.mark.asyncio
async def test_submit_rejects_duplicate(session, sample_user):
    session.add(sample_user)
    session.add(
        Chat(
            title="existing",
            username="demo_channel",
            chat_type=ChatType.CHANNEL,
            status=SubmissionStatus.APPROVED,
            member_count=1000,
            search_blob="existing demo_channel",
        )
    )
    await session.flush()
    fetcher = StubFetcher(result=_make_fetched())
    result = await submit_chat(
        session,
        raw_username="@demo_channel",
        submitter=sample_user,
        fetcher=fetcher,
        min_members=50,
    )
    assert result is SubmissionRejection.DUPLICATE


@pytest.mark.asyncio
async def test_submit_success_pending(session, sample_user):
    session.add(sample_user)
    await session.flush()
    fetcher = StubFetcher(result=_make_fetched())
    result = await submit_chat(
        session,
        raw_username="@demo_channel",
        submitter=sample_user,
        fetcher=fetcher,
        min_members=50,
        auto_approve=False,
    )
    assert isinstance(result, Chat)
    assert result.status == SubmissionStatus.PENDING
    assert result.username == "demo_channel"
    assert sample_user.submission_count == 1


@pytest.mark.asyncio
async def test_submit_success_auto_approved(session, sample_user):
    session.add(sample_user)
    await session.flush()
    fetcher = StubFetcher(result=_make_fetched())
    result = await submit_chat(
        session,
        raw_username="@demo_channel",
        submitter=sample_user,
        fetcher=fetcher,
        min_members=50,
        auto_approve=True,
    )
    assert isinstance(result, Chat)
    assert result.status == SubmissionStatus.APPROVED
