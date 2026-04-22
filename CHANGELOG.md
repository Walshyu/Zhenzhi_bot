# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Alembic database migrations (before v0.2.0).
- SQLite FTS5 full-text search (or Postgres + `tsvector`) to replace `LIKE`.
- `/report <chat_id>` abuse reporting flow.
- NSFW opt-in filter toggle.
- Media indexing (v0.3.0): `Media` table, `MessageHandler` for bot-joined groups.
- Optional Telethon worker for historical / private channel indexing (v0.4.0).
- Prometheus metrics, structured JSON logging, Sentry integration.

## [0.1.0] — 2026-04-22

### Added
- Initial MVP scaffold: Telegram search bot as a curated registry/directory.
- `python-telegram-bot` v21 async application.
- SQLAlchemy 2.x async with SQLite backend.
- User commands: `/start`, `/help`, `/add`, `/search`, `/browse`, `/mine`.
- Inline mode: `@zhenzhi_bot <keyword>` returns paginated article cards.
- Owner-only moderation: `/approve`, `/reject`, `/pending`, `/stats`, `/ban`, `/unban`, `/reindex`.
- In-memory token bucket rate limiting (per-user) for `/add` and `/search`.
- Submission validation: chat type, min members, duplicates, banned submitter.
- `BOT_TOKEN` redaction in logs.
- Multi-stage Dockerfile (non-root `app` user, healthcheck).
- `docker-compose.yml` with volume-mounted SQLite data dir.
- GitHub Actions: `ci.yml` (ruff + mypy + pytest matrix), `docker.yml` (GHCR multi-arch on tag push).
- Issue/PR templates, Dependabot (pip + github-actions weekly), CONTRIBUTING guide.
- Test suite: search service, registry service, config, formatting, handler shape tests (~65% target coverage).

[Unreleased]: https://github.com/walshyu/zhenzhi_bot/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/walshyu/zhenzhi_bot/releases/tag/v0.1.0
