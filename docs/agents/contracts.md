# Agent Contracts

## Shared Input
- `application`: 标准化融资申请。
- `external_snapshots`: 已查询到的订单、物流、验收、应收账款、黑名单快照。
- `knowledge_context`: 来自 RAG 的政策、案例、条款引用。

## Shared Output
- `summary`: 当前 agent 的中文摘要。
- `risk_flags[]`: 结构化风险标记。
- `evidence_refs[]`: 对应证据引用。
- `handoff_payload`: 传递给下一 agent 的结构化内容。

## Agent Roles
- `document_parser_agent`: 解析申请和合同检查输入。
- `authenticity_verification_agent`: 核对订单、物流、签收、验收真实性。
- `risk_rule_agent`: 解释命中的预审规则。
- `credit_recommendation_agent`: 归并规则与知识引用形成建议。
- `compliance_audit_agent`: 生成审计摘要和回放备注。

