# Decisions

## 2026-04-17

### D-001: Runtime Stack
- 使用 `Python + FastAPI + Typer` 作为首版可运行原型。
- 原因：便于快速构建规则引擎、CLI、测试和 Dify 周边资产。

### D-002: Data Storage
- 首版主数据、申请样例、回归案例均使用仓库内 JSON/JSONL 文件持久化。
- 原因：实现成本低，适合演示、回归和审计回放。

### D-003: Decision Ownership
- 最终三态结论由本地确定性规则引擎负责。
- RAG 只做政策、案例、合同条款的解释性引用。
- Dify agent 只做结构化分析与审计摘要，不直接覆盖规则真值。

### D-004: Audit Contract
- 每次预审必须生成唯一 `trace_id`，并持久化输入、外部快照、规则命中、RAG 引用、agent 摘要和最终结论。
- replay 基于历史申请重跑当前引擎，实现结果可追溯。
