# 贡献指南 / Contributing

感谢你对 **zhenzhi_bot** 的兴趣!本项目欢迎 Issue、讨论与 Pull Request。

## 开发环境

```bash
# 使用 uv(推荐)或 pip
uv sync --all-extras --dev
uv run pre-commit install
```

## 常用命令

| 命令 | 用途 |
|---|---|
| `uv run ruff check .` | Lint |
| `uv run ruff format .` | 格式化 |
| `uv run mypy src` | 静态类型检查 |
| `uv run pytest` | 运行测试 |
| `uv run pytest --cov=zhenzhi_bot` | 覆盖率报告 |
| `uv run python -m zhenzhi_bot` | 本地启动机器人 |

## 提交规范

采用 [Conventional Commits](https://www.conventionalcommits.org/) 风格:

```
feat:       新功能
fix:        Bug 修复
docs:       文档
style:      代码格式(不影响逻辑)
refactor:   重构(既非新增也非修复)
perf:       性能优化
test:       测试相关
build:      构建系统或依赖
ci:         CI 配置
chore:      其他杂项
```

## Pull Request 流程

1. Fork 仓库并基于 `main` 新建特性分支。
2. 保证 `uv run ruff check . && uv run mypy src && uv run pytest` 全部通过。
3. 更新 `CHANGELOG.md` 的 **Unreleased** 段。
4. 提交 PR 并按模板填写变更说明与测试方法。

## 报告问题

- **Bug**:使用 `bug_report` 模板,尽量附上复现步骤、日志片段(注意脱敏 BOT_TOKEN)、Python 版本。
- **功能建议**:使用 `feature_request` 模板,说明场景与预期行为。

## 行为准则

请友善、尊重,避免人身攻击。本项目仅作为信息目录,不对第三方频道/群组内容负责。

---

# Contributing (English summary)

Thanks for your interest. Install dev deps with `uv sync --all-extras --dev`, run `pre-commit install`, then `ruff`, `mypy`, and `pytest` must pass before submitting a PR. Use [Conventional Commits](https://www.conventionalcommits.org/) and update `CHANGELOG.md` under **Unreleased**. Use the issue templates to file bugs or feature requests.
