"""One-shot schema creation (MVP; replace with Alembic before v0.2.0)."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from zhenzhi_bot.db.models import Base
from zhenzhi_bot.db.session import init_engine

logger = logging.getLogger(__name__)


async def init_db(database_url: str) -> None:
    """Create the sqlite file directory (if needed) and run ``create_all``."""
    _ensure_sqlite_dir(database_url)
    engine = init_engine(database_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Schema create_all() completed")


def _ensure_sqlite_dir(database_url: str) -> None:
    if not database_url.startswith("sqlite"):
        return
    # sqlite+aiosqlite:///./data/zhenzhi.db  →  path part after the triple slash
    _, _, path_part = database_url.partition("///")
    if not path_part or path_part == ":memory:":
        return
    path = Path(path_part)
    if path.parent and not path.parent.exists():
        os.makedirs(path.parent, exist_ok=True)
