# Knowledge Design

## Collections
- `credit-policies`: 授信政策和人工复核升级条件。
- `approval-rules`: 审批规则与授信口径。
- `fraud-cases`: 欺诈案例与反欺诈信号。
- `contract-clauses`: 合同条款与风险解释。

## Document Format
- 每个知识文档使用 Markdown 编写。
- 每个文档头部包含 `doc_id`、`title`、`tags`。
- 切分片段保留原始 `doc_id`，用于 `EvidenceRef` 回链。

## Citation Rules
- RAG 只做证据补充，不直接覆盖规则引擎结论。
- 每次引用必须可映射到具体文档和片段摘要。
- 当知识库提示“政策要求升级人工复核”时，使用 `RAG_POLICY_ESCALATION`。
