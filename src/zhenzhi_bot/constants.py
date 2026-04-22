"""Shared enums and text constants."""

from __future__ import annotations

from enum import StrEnum


class ChatType(StrEnum):
    CHANNEL = "channel"
    GROUP = "group"
    SUPERGROUP = "supergroup"
    BOT = "bot"


class SubmissionStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class SubmissionAction(StrEnum):
    SUBMIT = "submit"
    APPROVE = "approve"
    REJECT = "reject"
    EDIT = "edit"


USERNAME_REGEX = r"^[A-Za-z][A-Za-z0-9_]{4,31}$"

WELCOME_TEXT = (
    "👋 欢迎使用 *zhenzhi\\_bot* — Telegram 频道/群组搜索机器人\n\n"
    "常用命令:\n"
    "• /search `关键词` — 搜索目录\n"
    "• /add `@channel` — 提交一个频道/群组\n"
    "• /browse — 按标签浏览\n"
    "• /mine — 查看我的提交\n"
    "• /help — 更多帮助\n\n"
    "也可以直接在任意聊天里输入 `@zhenzhi_bot 关键词` 使用 Inline 搜索。"
)

HELP_TEXT = (
    "*使用说明*\n\n"
    "*提交频道*:发送 `/add @channel_name`,机器人会校验频道存在且成员数达标,"
    "然后进入待审队列。管理员审核通过后即可被搜索。\n\n"
    "*搜索*:`/search 关键词`,或在任意聊天里 `@zhenzhi_bot 关键词`。\n\n"
    "*限流*:每小时最多提交 5 次。\n\n"
    "*免责声明*:本机器人仅作为信息目录,不对第三方内容负责。"
)

SUBMISSION_ACCEPTED = "✅ 已收到你的提交,进入审核队列。审核通过后会私信通知你。"
SUBMISSION_DUPLICATE = "⚠️ 该频道已在目录中。"
SUBMISSION_TOO_SMALL = "⚠️ 成员数不足 {min_members},暂不收录。"
SUBMISSION_BAD_USERNAME = "⚠️ username 格式不正确,应为 `@letter_digits_underscore` (5-32 字符)。"
SUBMISSION_BOT_NOT_ACCEPTED = "⚠️ 机器人类账号不收录。"
SUBMISSION_RATE_LIMIT = "⚠️ 提交过于频繁,请稍后再试(每小时最多 {n} 次)。"
SUBMISSION_USER_BANNED = "⚠️ 你已被封禁,无法提交。"
SEARCH_EMPTY = "🔍 未找到匹配结果。试试别的关键词?"
SEARCH_NO_QUERY = "用法:`/search 关键词`"
NOT_AUTHORIZED = "⛔ 你没有执行此命令的权限。"
