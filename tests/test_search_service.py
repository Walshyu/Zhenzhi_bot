"""Search service tests with real in-memory SQLite."""

from __future__ import annotations

import pytest

from zhenzhi_bot.services.search import count_approved, search_chats


@pytest.mark.asyncio
async def test_empty_query_returns_top_approved(session, seeded_chats):
    session.add_all(seeded_chats)
    await session.commit()

    results = await search_chats(session, "", limit=10)
    usernames = {r.username for r in results}
    # pending_test and nsfw_channel filtered
    assert "python_dev_zh" in usernames
    assert "crypto_news_cn" in usernames
    assert "pending_test" not in usernames
    assert "nsfw_channel" not in usernames


@pytest.mark.asyncio
async def test_query_matches_title_case_insensitive(session, seeded_chats):
    session.add_all(seeded_chats)
    await session.commit()

    results = await search_chats(session, "PYTHON")
    assert len(results) == 1
    assert results[0].username == "python_dev_zh"


@pytest.mark.asyncio
async def test_query_matches_chinese(session, seeded_chats):
    session.add_all(seeded_chats)
    await session.commit()

    results = await search_chats(session, "区块链")
    assert len(results) == 1
    assert results[0].username == "crypto_news_cn"


@pytest.mark.asyncio
async def test_order_by_member_count(session, seeded_chats):
    session.add_all(seeded_chats)
    await session.commit()

    results = await search_chats(session, "")
    # crypto (12000) should come before python (5000)
    assert results[0].username == "crypto_news_cn"
    assert results[1].username == "python_dev_zh"


@pytest.mark.asyncio
async def test_pagination(session, seeded_chats):
    session.add_all(seeded_chats)
    await session.commit()

    page1 = await search_chats(session, "", limit=1, offset=0)
    page2 = await search_chats(session, "", limit=1, offset=1)
    assert len(page1) == 1 and len(page2) == 1
    assert page1[0].username != page2[0].username


@pytest.mark.asyncio
async def test_include_nsfw_opt_in(session, seeded_chats):
    session.add_all(seeded_chats)
    await session.commit()

    default = await search_chats(session, "")
    assert all(r.username != "nsfw_channel" for r in default)

    with_nsfw = await search_chats(session, "", include_nsfw=True)
    assert any(r.username == "nsfw_channel" for r in with_nsfw)


@pytest.mark.asyncio
async def test_count_approved(session, seeded_chats):
    session.add_all(seeded_chats)
    await session.commit()

    # approved: python_dev_zh, crypto_news_cn, nsfw_channel(still approved status)
    assert await count_approved(session) == 3
