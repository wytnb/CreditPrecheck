---
doc_id: FRAUD-001
title: 欺诈案例库
tags:
  - fraud-cases
  - duplicate-financing
  - signature-fraud
collection: fraud-cases
---

# 欺诈案例库

## 1. 伪造签收
供应商提交的物流单显示已签收，但签收时间晚于融资申请时间，且签收人姓名与收货主体不一致。该场景通常命中 `LOGISTICS_EXCEPTION`，并触发人工核验或拒绝。

## 2. 重复融资
同一应收账款已在其他机构融资，或同一发票号被多次提交。该场景命中 `RECEIVABLE_DUPLICATE_FINANCING`，属于强拒绝。

## 3. 买方不一致
订单、合同、应收账款中的买方主体不一致，或者系统核验出的核心企业与申请材料不一致。该场景命中 `ORDER_BUYER_MISMATCH`，通常需要拒绝。

## 4. 物流与验收倒挂
申请提交时已声称完成验收，但外部物流仍显示未送达，或者验收时间早于出库时间。该场景通常命中 `DATA_INCONSISTENT`，并要求进一步核验。

## 5. 黑名单关联主体
供应商、买方、担保方或关联交易主体出现在黑名单清单中。该场景命中 `BLACKLISTED_SUPPLIER` 或 `BLACKLISTED_BUYER`，属于强拒绝。

## 6. 合同限制性条款隐匿
合同中存在禁止转让、付款需书面同意、保留抵销权等限制性条款，但申请材料未显式披露。该场景应命中合同类风险原因码，并触发复核或拒绝。

