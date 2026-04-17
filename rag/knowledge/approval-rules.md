---
doc_id: RULE-001
title: 审批规则库
tags:
  - approval-rules
  - reason-codes
  - decision-engine
collection: approval-rules
---

# 审批规则库

## 1. 订单真实性规则

- 若订单不存在，输出 `ORDER_NOT_FOUND`。
- 若订单状态不是 `CONFIRMED`，输出 `ORDER_STATUS_INVALID`。
- 若订单买方与融资申请买方不一致，输出 `ORDER_BUYER_MISMATCH`。

## 2. 物流与签收规则

- 若物流记录缺失，输出 `LOGISTICS_MISSING`。
- 若物流状态为异常或签收信息存在矛盾，输出 `LOGISTICS_EXCEPTION`。
- 若验收记录缺失，输出 `ACCEPTANCE_MISSING`。
- 若验收处于待处理状态，输出 `ACCEPTANCE_PENDING`。
- 若验收被拒绝，输出 `ACCEPTANCE_REJECTED`。

## 3. 应收账款规则

- 若同一应收账款已经被融资，输出 `RECEIVABLE_DUPLICATE_FINANCING`。
- 若应收账款已逾期，输出 `RECEIVABLE_OVERDUE`。
- 若应收账款存在争议，输出 `RECEIVABLE_DISPUTED`。

## 4. 合同规则

- 若合同禁止转让，输出 `CONTRACT_ASSIGNMENT_PROHIBITED`。
- 若付款期限过长、争议条款缺失或条款风险过高，输出 `CONTRACT_PAYMENT_TERMS_RISK`。

## 5. 历史履约规则

- 若供应商履约率显著低于阈值，输出 `SUPPLIER_POOR_PERFORMANCE`。
- 若知识库或外部资料提示政策升级人工复核，输出 `RAG_POLICY_ESCALATION`。
- 若多个信号互相矛盾，输出 `DATA_INCONSISTENT`。

## 6. 正向结论规则

- 只有在未命中强拒绝规则、且关键证据链完整时，才可输出 `READY_FOR_APPROVAL`。

