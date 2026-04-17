# Testing And Verification

## Test Layers
- 单元测试：规则判定、证据生成、审计序列化。
- 契约测试：API schema、模拟查询字段、agent YAML 结构。
- 集成测试：一次完整预审、trace 查询与 replay。
- 回归测试：至少 9 类风险案例。

## Required Regression Themes
- 正常流通过。
- 物流缺失。
- 伪造或异常签收。
- 验收未完成。
- 合同转让受限。
- 黑名单命中。
- 重复融资。
- 时序不一致。
- 数据缺失导致人工复核。

## Verification Log
- 2026-04-17:
  - 执行 `python -m compileall src tests`，通过。
  - 执行 `PYTHONPATH=src python -m pytest -q`，`34 passed`。
  - 执行 `PYTHONPATH=src python -m credit_precheck.cli eval-regression`，全部通过。
  - 执行单次 smoke：从 `datasets/seed/applications.jsonl` 读取首条申请，成功生成 `trace_id` 并完成 replay。

## Environment Notes
- 当前 Windows 环境的 `pip 21.1.3` 不支持本项目 `pyproject.toml` 的 editable 安装，因此本项目文档默认使用 `python -m pip install --user .[dev]`。
