# zhenzhi_bot · 真知

> Telegram 群组/频道/媒体搜索机器人(中文目录型)。基于 `python-telegram-bot` v21 异步框架。

_**English**: A Telegram directory/search bot for groups, channels, and media. Users submit channels, the owner approves, and anyone can search via command or inline mode (`@zhenzhi_bot keyword`)._

[![CI](https://github.com/walshyu/zhenzhi_bot/actions/workflows/ci.yml/badge.svg)](https://github.com/walshyu/zhenzhi_bot/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

---

## ✨ 功能特性

- 🔍 **关键词搜索**:`/search 区块链` 或 `@zhenzhi_bot 区块链` Inline 搜索
- 📚 **目录浏览**:`/browse` 按标签浏览优质频道
- ➕ **用户提交**:`/add @channel_name` 一键提交待审频道
- 👮 **审核工作流**:管理员一键批准/拒绝,DM 推送,带审计日志
- 🔒 **基础安全**:BOT_TOKEN 日志脱敏、限流、输入校验、OWNER 守卫
- 🐳 **开箱部署**:多阶段 Docker 镜像 + docker-compose
- 🧪 **质量保证**:ruff + mypy + pytest,~65% 覆盖率,CI 全自动

## 🚀 快速开始

### 环境要求

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)(推荐,比 pip 快 10-100 倍)
- 一个 Telegram Bot Token(从 [@BotFather](https://t.me/BotFather) 获取)

### 本地运行

```bash
git clone https://github.com/walshyu/zhenzhi_bot.git
cd zhenzhi_bot
uv sync --all-extras --dev
cp .env.example .env   # 编辑 .env 填入 BOT_TOKEN 与 OWNER_ID
uv run python -m zhenzhi_bot
```

看到 `Application started` 后,在 Telegram 里给机器人发 `/start`。

### Docker 部署

```bash
cp .env.example .env   # 填入 BOT_TOKEN 与 OWNER_ID
docker compose up -d
docker compose logs -f bot
```

数据持久化在 `./data/zhenzhi.db`。

## 📖 命令一览

### 用户命令

| 命令 | 说明 |
|---|---|
| `/start` | 显示欢迎信息 |
| `/help` | 命令帮助 + 使用说明 |
| `/add @channel_name` | 提交一个频道/群组到目录(进入待审队列) |
| `/search <关键词>` | 关键词搜索(分页,每页 5 条) |
| `/browse` | 按标签浏览 |
| `/mine` | 查看我的提交及审核状态 |
| `@zhenzhi_bot <关键词>` | Inline 模式搜索(任意聊天里都能用) |

### 管理员命令(仅 `OWNER_ID`)

| 命令 | 说明 |
|---|---|
| `/pending` | 查看待审提交列表 |
| `/approve <chat_id>` | 批准一个提交 |
| `/reject <chat_id> [原因]` | 拒绝一个提交 |
| `/stats` | 系统统计(总数、今日提交、审核进度) |
| `/ban <user_id>` `/unban <user_id>` | 封禁/解封提交者 |
| `/reindex` | 重建 `search_blob` 索引 |

## ⚙️ 配置项

通过 `.env` 文件或环境变量配置:

| 变量 | 必填 | 默认 | 说明 |
|---|---|---|---|
| `BOT_TOKEN` | ✅ | — | Telegram Bot Token |
| `OWNER_ID` | ✅ | — | 管理员 Telegram 用户 ID(数字) |
| `DATABASE_URL` | ❌ | `sqlite+aiosqlite:///./data/zhenzhi.db` | 数据库连接串 |
| `LOG_LEVEL` | ❌ | `INFO` | 日志等级 |
| `AUTO_APPROVE` | ❌ | `false` | 是否自动通过提交 |
| `MIN_MEMBERS` | ❌ | `50` | 最低成员数要求 |
| `RATE_LIMIT_PER_HOUR` | ❌ | `5` | 每用户每小时最多提交次数 |
| `SEARCH_PAGE_SIZE` | ❌ | `5` | 搜索结果每页条数 |
| `INLINE_CACHE_TIME` | ❌ | `60` | Inline 结果缓存秒数 |
| `ENV` | ❌ | `prod` | 环境标识(`prod` / `dev`) |

## 🛠️ 开发

```bash
uv sync --all-extras --dev
uv run pre-commit install
uv run ruff check .
uv run ruff format .
uv run mypy src
uv run pytest --cov=zhenzhi_bot
```

## 📸 截图

_待补充 — `docs/screenshots/*.png`_

## 🤝 贡献

欢迎 Issue 与 PR!见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 📜 许可证

[MIT](./LICENSE)

## ⚠️ 免责声明

本机器人仅作为信息目录,不对第三方频道/群组内容负责,不对任何用户提交的内容背书。如遇侵权、违法或违规内容,请通过 Issue 或 DM 管理员举报。
