# CreditPrecheck

CreditPrecheck 是一个供应链金融授信预审 MVP。它提供本地可运行的 FastAPI 服务和 CLI，用模拟订单、物流、签收、验收、应收账款、黑名单数据完成融资申请预审，并生成可回放的审计链路。

## 当前范围
- 模拟 4 类核验系统：核心企业订单、物流/签收、应收账款台账、黑名单/风险规则。
- 规则引擎输出三态结论：`APPROVE_RECOMMENDED`、`MANUAL_REVIEW_RECOMMENDED`、`REJECTED`。
- 提供 RAG 知识资产和 Dify 多智能体 YAML 导入文件。
- 提供风险案例回归测试集、CLI 批量回归入口和审计重放。

## 快速开始
```bash
python -m pip install --user .[dev]
python -m credit_precheck.cli seed-data
python -m uvicorn credit_precheck.api.app:create_app --factory --reload
python -m credit_precheck.cli run --application datasets/seed/sample-application.json
python -m credit_precheck.cli eval-regression
```

如果你的环境已经把 `credit-precheck` 脚本目录加入 `PATH`，也可以直接使用 `credit-precheck ...`。

## 主要目录
- `src/credit_precheck/`: API、领域模型、模拟系统、规则引擎、审计逻辑。
- `datasets/seed/`: 种子主数据和示例申请。
- `datasets/regression/`: 风险案例回归集与期望结果。
- `rag/knowledge/`: Dify 可导入的知识文档。
- `dify/agents/`: 5 个多智能体 YAML。
- `docs/`: 项目事实源、决策、测试与协作文档。

## 入口文档
- 人类入口：[docs/INDEX.md](./docs/INDEX.md)
- AI 协作约束：[AGENTS.md](./AGENTS.md)
