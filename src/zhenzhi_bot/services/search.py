"""Search service — queries the `chat` table."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from zhenzhi_bot.constants import SubmissionStatus
from zhenzhi_bot.db.models import Chat


@dataclass(frozen=True)
class SearchResult:
    id: int
    title: str
    username: str | None
    description: str | None
    member_count: int | None
    tags: tuple[str, ...]

    @classmethod
    def from_chat(cls, chat: Chat) -> SearchResult:
        return cls(
            id=chat.id,
            title=chat.title,
            username=chat.username,
            description=chat.description,
            member_count=chat.member_count,
            tags=tuple(t.name for t in chat.tags),
        )


async def search_chats(
    session: AsyncSession,
    query: str,
    *,
    limit: int = 5,
    offset: int = 0,
    include_nsfw: bool = False,
) -> list[SearchResult]:
    """Keyword search over approved chats (LIKE %query% on title/description/username/search_blob).

    Returns up to ``limit`` results, ordered by ``member_count`` desc.
    Empty query returns the top chats (a.k.a. "热门" list).
    """
    stmt = select(Chat).where(Chat.status == SubmissionStatus.APPROVED)
    if not include_nsfw:
        stmt = stmt.where(Chat.nsfw.is_(False))

    if query.strip():
        like = f"%{query.strip().lower()}%"
        stmt = stmt.where(
            or_(
                Chat.title.ilike(like),
                Chat.username.ilike(like),
                Chat.description.ilike(like),
                Chat.search_blob.ilike(like),
            )
        )

    stmt = (
        stmt.order_by(Chat.member_count.desc().nulls_last(), Chat.id.desc())
        .limit(limit)
        .offset(offset)
    )
    rows = (await session.execute(stmt)).scalars().all()
    return [SearchResult.from_chat(c) for c in rows]


async def count_approved(session: AsyncSession) -> int:
    """Return total count of approved chats."""
    from sqlalchemy import func  # local to keep top imports tight

    stmt = select(func.count()).select_from(Chat).where(Chat.status == SubmissionStatus.APPROVED)
    result = await session.execute(stmt)
    return int(result.scalar_one())
