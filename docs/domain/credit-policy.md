# Credit Policy And Domain Contract

## Decision States
- `APPROVE_RECOMMENDED`: 数据一致，未命中拒绝或人工复核规则。
- `MANUAL_REVIEW_RECOMMENDED`: 存在缺失、待确认或轻中度风险，需要人工介入。
- `REJECTED`: 命中黑名单、重复融资、严重合同限制、订单真实性缺失等拒绝规则。

## Core Entities
- `SupplierProfile`
- `BuyerProfile`
- `OrderRecord`
- `LogisticsRecord`
- `AcceptanceRecord`
- `ReceivableRecord`
- `FinancingApplication`
- `ContractClauseCheck`
- `RuleHit`
- `EvidenceRef`
- `PrecheckDecision`
- `AuditTrace`

## Required Response Fields
- `decision`
- `reason_codes[]`
- `rule_hits[]`
- `evidence[]`
- `trace_id`

## Stable Reason Codes
- `BLACKLISTED_SUPPLIER`
- `BLACKLISTED_BUYER`
- `ORDER_NOT_FOUND`
- `ORDER_STATUS_INVALID`
- `ORDER_BUYER_MISMATCH`
- `LOGISTICS_MISSING`
- `LOGISTICS_EXCEPTION`
- `ACCEPTANCE_MISSING`
- `ACCEPTANCE_PENDING`
- `ACCEPTANCE_REJECTED`
- `RECEIVABLE_DUPLICATE_FINANCING`
- `RECEIVABLE_OVERDUE`
- `RECEIVABLE_DISPUTED`
- `CONTRACT_ASSIGNMENT_PROHIBITED`
- `CONTRACT_PAYMENT_TERMS_RISK`
- `SUPPLIER_POOR_PERFORMANCE`
- `RAG_POLICY_ESCALATION`
- `DATA_INCONSISTENT`
- `READY_FOR_APPROVAL`

