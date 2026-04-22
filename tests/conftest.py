"""Shared pytest fixtures."""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from zhenzhi_bot.constants import ChatType, SubmissionStatus
from zhenzhi_bot.db.models import Base, Chat, User


@pytest_asyncio.fixture
async def engine():
    """Fresh in-memory SQLite per test."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def session(engine) -> AsyncIterator[AsyncSession]:
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as s:
        yield s


@pytest.fixture
def seeded_chats() -> list[Chat]:
    """Deterministic fixture data for search tests."""
    return [
        Chat(
            title="Python 开发者",
            username="python_dev_zh",
            description="Python 中文开发者社区",
            chat_type=ChatType.CHANNEL,
            member_count=5000,
            status=SubmissionStatus.APPROVED,
            search_blob="python 开发者 python_dev_zh python 中文开发者社区",
        ),
        Chat(
            title="区块链资讯",
            username="crypto_news_cn",
            description="Blockchain 每日新闻",
            chat_type=ChatType.CHANNEL,
            member_count=12000,
            status=SubmissionStatus.APPROVED,
            search_blob="区块链资讯 crypto_news_cn blockchain 每日新闻",
        ),
        Chat(
            title="测试待审",
            username="pending_test",
            description="Should not appear in search",
            chat_type=ChatType.CHANNEL,
            member_count=100,
            status=SubmissionStatus.PENDING,
            search_blob="测试待审 pending_test should not appear",
        ),
        Chat(
            title="NSFW Channel",
            username="nsfw_channel",
            description="Adult content",
            chat_type=ChatType.CHANNEL,
            member_count=999,
            status=SubmissionStatus.APPROVED,
            nsfw=True,
            search_blob="nsfw channel adult content",
        ),
    ]


@pytest.fixture
def sample_user() -> User:
    return User(tg_user_id=100200300, username="alice", first_name="Alice")
