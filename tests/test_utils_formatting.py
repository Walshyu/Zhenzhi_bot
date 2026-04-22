"""Tests for MarkdownV2 escaping and chat card rendering."""

from __future__ import annotations

import pytest

from zhenzhi_bot.utils.formatting import escape_markdown_v2, format_chat_card


@pytest.mark.parametrize(
    "ch",
    list("_*[]()~`>#+-=|{}.!"),
)
def test_escape_markdown_v2_escapes_each_reserved_char(ch):
    assert escape_markdown_v2(ch) == "\\" + ch


def test_escape_markdown_v2_complex_string():
    result = escape_markdown_v2("hello_world (v1.0)!")
    assert result == r"hello\_world \(v1\.0\)\!"


def test_format_chat_card_basic():
    card = format_chat_card(
        title="Test Channel",
        username="test_ch",
        member_count=123,
        description="A demo.",
        tags=["python", "chinese"],
    )
    assert "*Test Channel*" in card
    assert "@test\\_ch" in card
    assert "123 人" in card
    assert "A demo\\." in card


def test_format_chat_card_truncates_long_description():
    long_desc = "x" * 500
    card = format_chat_card(title="T", username=None, member_count=None, description=long_desc)
    assert "…" in card


def test_format_chat_card_omits_optional_fields():
    card = format_chat_card(title="Solo", username=None, member_count=None, description=None)
    assert card == "*Solo*"
