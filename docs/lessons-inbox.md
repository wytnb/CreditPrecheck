# Lessons Inbox

## 2026-04-17
- Windows 上的 `pip 21.1.3` 对 `pyproject.toml` editable 安装支持不足；本仓库优先使用 `python -m pip install --user .[dev]` 做本地验证。
- 如果脚本目录不在 `PATH`，优先使用 `python -m credit_precheck.cli ...`，不要假设 `credit-precheck` 可直接执行。
