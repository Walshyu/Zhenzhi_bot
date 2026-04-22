"""Text formatting helpers."""

from __future__ import annotations

# MarkdownV2 reserved characters per Telegram Bot API docs.
_MDV2_RESERVED = r"_*[]()~`>#+-=|{}.!"
_MDV2_TRANS = str.maketrans({c: "\\" + c for c in _MDV2_RESERVED})


def escape_markdown_v2(text: str) -> str:
    """Escape all 18 MarkdownV2 reserved characters."""
    return text.translate(_MDV2_TRANS)


def format_chat_card(
    *,
    title: str,
    username: str | None,
    member_count: int | None,
    description: str | None,
    tags: list[str] | None = None,
) -> str:
    """Render a chat entry as a MarkdownV2 card (used in /search and inline)."""
    parts: list[str] = [f"*{escape_markdown_v2(title)}*"]
    meta: list[str] = []
    if username:
        meta.append(f"@{escape_markdown_v2(username)}")
    if member_count is not None:
        meta.append(f"{member_count} 人")
    if tags:
        meta.append("·".join(escape_markdown_v2(t) for t in tags[:3]))
    if meta:
        parts.append(" · ".join(meta))
    if description:
        desc = description.strip().replace("\n", " ")
        if len(desc) > 120:
            desc = desc[:117] + "…"
        parts.append(escape_markdown_v2(desc))
    return "\n".join(parts)
