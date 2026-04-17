from __future__ import annotations

import json
from dataclasses import dataclass
from hashlib import sha1
from typing import Any, Dict, List, Optional, Sequence, Tuple

from pydantic import BaseModel, Field

from credit_precheck.domain import (
    AcceptanceRecord,
    AcceptanceStatus,
    AuditEvent,
    AuditTrace,
    BuyerProfile,
    Decision,
    EvidenceRef,
    FinancingApplication,
    LogisticsRecord,
    LogisticsStatus,
    OrderRecord,
    OrderStatus,
    PrecheckDecision,
    ReceivableRecord,
    ReceivableStatus,
    RuleHit,
    SupplierProfile,
)
from credit_precheck.domain.reason_codes import (
    REASON_ACCEPTANCE_MISSING,
    REASON_ACCEPTANCE_PENDING,
    REASON_ACCEPTANCE_REJECTED,
    REASON_BLACKLISTED_BUYER,
    REASON_BLACKLISTED_SUPPLIER,
    REASON_CONTRACT_ASSIGNMENT_PROHIBITED,
    REASON_CONTRACT_PAYMENT_TERMS_RISK,
    REASON_DATA_INCONSISTENT,
    REASON_LOGISTICS_EXCEPTION,
    REASON_LOGISTICS_MISSING,
    REASON_ORDER_BUYER_MISMATCH,
    REASON_ORDER_NOT_FOUND,
    REASON_ORDER_STATUS_INVALID,
    REASON_RECEIVABLE_DISPUTED,
    REASON_RECEIVABLE_DUPLICATE_FINANCING,
    REASON_RECEIVABLE_OVERDUE,
    REASON_READY_FOR_APPROVAL,
    REASON_SUPPLIER_POOR_PERFORMANCE,
)

ENGINE_VERSION = "0.1.0"
SEVERITY_INFO = "INFO"
SEVERITY_LOW = "LOW"
SEVERITY_MEDIUM = "MEDIUM"
SEVERITY_HIGH = "HIGH"
SEVERITY_CRITICAL = "CRITICAL"

_FATAL_DECISION_CODES = {
    REASON_BLACKLISTED_SUPPLIER,
    REASON_BLACKLISTED_BUYER,
    REASON_ORDER_NOT_FOUND,
    REASON_ORDER_STATUS_INVALID,
    REASON_ORDER_BUYER_MISMATCH,
    REASON_ACCEPTANCE_REJECTED,
    REASON_RECEIVABLE_DUPLICATE_FINANCING,
    REASON_RECEIVABLE_OVERDUE,
    REASON_RECEIVABLE_DISPUTED,
    REASON_CONTRACT_ASSIGNMENT_PROHIBITED,
}


@dataclass(frozen=True)
class _Finding:
    reason_code: str
    severity: str
    message: str
    evidence_ids: Tuple[str, ...]


class CreditAssessmentInput(BaseModel):
    application: FinancingApplication
    supplier: SupplierProfile
    buyer: BuyerProfile
    order: OrderRecord
    logistics: Optional[LogisticsRecord] = None
    acceptance: Optional[AcceptanceRecord] = None
    receivable: ReceivableRecord
    blacklisted_supplier_ids: List[str] = Field(default_factory=list)
    blacklisted_buyer_ids: List[str] = Field(default_factory=list)
    rag_citations: List[EvidenceRef] = Field(default_factory=list)
    agent_summaries: List[Dict[str, Any]] = Field(default_factory=list)


class PrecheckSimulators(BaseModel):
    supplier: SupplierProfile
    buyer: BuyerProfile
    order: OrderRecord
    receivable: ReceivableRecord
    logistics: Optional[LogisticsRecord] = None
    acceptance: Optional[AcceptanceRecord] = None
    blacklisted_supplier_ids: List[str] = Field(default_factory=list)
    blacklisted_buyer_ids: List[str] = Field(default_factory=list)
    snapshots: Dict[str, Any] = Field(default_factory=dict)


class KnowledgeBase(BaseModel):
    rag_citations: List[EvidenceRef] = Field(default_factory=list)
    agent_summaries: List[Dict[str, Any]] = Field(default_factory=list)
    snapshots: Dict[str, Any] = Field(default_factory=dict)


class PrecheckEngine:
    def __init__(
        self,
        min_auto_approve_fulfillment_rate: float = 0.80,
        poor_performance_review_rate: float = 0.75,
        contract_risk_term_days: int = 60,
        contract_max_term_days: int = 90,
    ) -> None:
        self.min_auto_approve_fulfillment_rate = min_auto_approve_fulfillment_rate
        self.poor_performance_review_rate = poor_performance_review_rate
        self.contract_risk_term_days = contract_risk_term_days
        self.contract_max_term_days = contract_max_term_days

    def evaluate(
        self,
        application: FinancingApplication,
        simulators: PrecheckSimulators,
        knowledge_base: KnowledgeBase | None = None,
        trace_id: str | None = None,
    ) -> AuditTrace:
        knowledge_base = knowledge_base or KnowledgeBase()
        assessment = CreditAssessmentInput(
            application=application,
            supplier=simulators.supplier,
            buyer=simulators.buyer,
            order=simulators.order,
            logistics=simulators.logistics,
            acceptance=simulators.acceptance,
            receivable=simulators.receivable,
            blacklisted_supplier_ids=simulators.blacklisted_supplier_ids,
            blacklisted_buyer_ids=simulators.blacklisted_buyer_ids,
            rag_citations=list(knowledge_base.rag_citations),
            agent_summaries=list(knowledge_base.agent_summaries),
        )
        return self.evaluate_assessment(
            assessment,
            trace_id=trace_id,
            simulator_snapshots=simulators.snapshots,
            knowledge_snapshots=knowledge_base.snapshots,
        )

    def evaluate_assessment(
        self,
        assessment: CreditAssessmentInput,
        trace_id: str | None = None,
        simulator_snapshots: Dict[str, Any] | None = None,
        knowledge_snapshots: Dict[str, Any] | None = None,
    ) -> AuditTrace:
        evidence = self._build_evidence(assessment)
        findings = self._build_findings(assessment)
        decision = self._build_decision(assessment, evidence, findings, trace_id=trace_id)
        return AuditTrace(
            trace_id=decision.trace_id,
            application=assessment.application,
            decision=decision,
            external_snapshots={
                "assessment": assessment.model_dump(mode="json"),
                "simulators": simulator_snapshots or {},
                "knowledge_base": knowledge_snapshots or {},
            },
            rag_citations=list(assessment.rag_citations),
            agent_summaries=list(assessment.agent_summaries),
            events=self._build_events(assessment, decision, findings),
            version=ENGINE_VERSION,
        )

    def _build_evidence(self, assessment: CreditAssessmentInput) -> List[EvidenceRef]:
        evidence = [
            EvidenceRef(
                source_type="application",
                source_id=assessment.application.application_id,
                summary="Application submitted",
                excerpt=assessment.application.model_dump_json(),
            ),
            EvidenceRef(
                source_type="supplier",
                source_id=assessment.supplier.supplier_id,
                summary=f"Supplier {assessment.supplier.supplier_name} verified",
                excerpt=assessment.supplier.model_dump_json(),
            ),
            EvidenceRef(
                source_type="buyer",
                source_id=assessment.buyer.buyer_id,
                summary=f"Buyer {assessment.buyer.buyer_name} verified",
                excerpt=assessment.buyer.model_dump_json(),
            ),
            EvidenceRef(
                source_type="order",
                source_id=assessment.order.order_id,
                summary=f"Order {assessment.order.order_id} loaded",
                excerpt=assessment.order.model_dump_json(),
            ),
            self._optional_evidence("logistics", assessment.logistics, assessment.application.shipment_id, "Logistics record"),
            self._optional_evidence(
                "acceptance",
                assessment.acceptance,
                assessment.acceptance.acceptance_id if assessment.acceptance is not None else assessment.application.order_id,
                "Acceptance record",
            ),
            EvidenceRef(
                source_type="receivable",
                source_id=assessment.receivable.receivable_id,
                summary=f"Receivable {assessment.receivable.receivable_id} loaded",
                excerpt=assessment.receivable.model_dump_json(),
            ),
            EvidenceRef(
                source_type="contract",
                source_id=assessment.application.contract_check.contract_id,
                summary="Contract terms verified",
                excerpt=assessment.application.contract_check.model_dump_json(),
            ),
        ]
        if assessment.supplier.supplier_id in assessment.blacklisted_supplier_ids:
            evidence.append(
                EvidenceRef(
                    source_type="blacklist",
                    source_id=assessment.supplier.supplier_id,
                    summary="Supplier blacklist hit",
                    excerpt=json.dumps({"listed": True, "entity_type": "supplier", "entity_id": assessment.supplier.supplier_id}),
                )
            )
        if assessment.buyer.buyer_id in assessment.blacklisted_buyer_ids:
            evidence.append(
                EvidenceRef(
                    source_type="blacklist",
                    source_id=assessment.buyer.buyer_id,
                    summary="Buyer blacklist hit",
                    excerpt=json.dumps({"listed": True, "entity_type": "buyer", "entity_id": assessment.buyer.buyer_id}),
                )
            )
        return evidence

    def _optional_evidence(self, source_type: str, record: Optional[BaseModel], source_id: str, label: str) -> EvidenceRef:
        if record is None:
            return EvidenceRef(
                source_type=source_type,
                source_id=f"{source_id}:missing",
                summary=f"{label} missing",
                excerpt=None,
            )
        return EvidenceRef(
            source_type=source_type,
            source_id=source_id,
            summary=f"{label} loaded",
            excerpt=record.model_dump_json(),
        )

    def _build_findings(self, assessment: CreditAssessmentInput) -> List[_Finding]:
        findings: List[_Finding] = []

        def add(reason_code: str, severity: str, message: str, evidence_ids: Sequence[str]) -> None:
            findings.append(_Finding(reason_code=reason_code, severity=severity, message=message, evidence_ids=tuple(evidence_ids)))

        if assessment.supplier.supplier_id in assessment.blacklisted_supplier_ids:
            add(REASON_BLACKLISTED_SUPPLIER, SEVERITY_CRITICAL, "Supplier is blacklisted", ["supplier", "application"])

        if assessment.buyer.buyer_id in assessment.blacklisted_buyer_ids:
            add(REASON_BLACKLISTED_BUYER, SEVERITY_CRITICAL, "Buyer is blacklisted", ["buyer", "application"])

        if assessment.order.order_id != assessment.application.order_id:
            add(REASON_ORDER_NOT_FOUND, SEVERITY_CRITICAL, "Application order id does not match simulated order", ["application", "order"])

        if assessment.order.supplier_id != assessment.application.supplier_id or assessment.order.buyer_id != assessment.application.buyer_id:
            add(REASON_ORDER_BUYER_MISMATCH, SEVERITY_CRITICAL, "Order parties do not match application", ["application", "order", "supplier", "buyer"])

        if assessment.order.status != OrderStatus.CONFIRMED or not assessment.order.is_authentic:
            add(REASON_ORDER_STATUS_INVALID, SEVERITY_CRITICAL, f"Order status is invalid: {assessment.order.status}", ["order", "application"])

        if assessment.logistics is None or assessment.logistics.order_id != assessment.application.order_id:
            add(REASON_LOGISTICS_MISSING, SEVERITY_MEDIUM, "Logistics snapshot missing or not linked to the application order", ["logistics", "application", "order"])
        elif assessment.logistics.status == LogisticsStatus.EXCEPTION:
            add(REASON_LOGISTICS_EXCEPTION, SEVERITY_HIGH, "Logistics status indicates an exception", ["logistics", "order"])
        elif assessment.logistics.status in {LogisticsStatus.MISSING, LogisticsStatus.IN_TRANSIT} or assessment.logistics.signed_at is None:
            add(REASON_LOGISTICS_MISSING, SEVERITY_MEDIUM, "Logistics evidence is incomplete", ["logistics", "order"])

        if (
            assessment.logistics is not None
            and assessment.logistics.consignee_name
            and assessment.buyer.buyer_name not in assessment.logistics.consignee_name
        ):
            add(REASON_DATA_INCONSISTENT, SEVERITY_HIGH, "Logistics consignee does not match buyer receiving entity", ["logistics", "buyer", "order"])

        if assessment.acceptance is None or assessment.acceptance.order_id != assessment.application.order_id:
            add(REASON_ACCEPTANCE_MISSING, SEVERITY_MEDIUM, "Acceptance snapshot missing or not linked to the application order", ["acceptance", "application", "order"])
        elif assessment.acceptance.status == AcceptanceStatus.MISSING:
            add(REASON_ACCEPTANCE_MISSING, SEVERITY_MEDIUM, "Acceptance record missing", ["acceptance", "order"])
        elif assessment.acceptance.status == AcceptanceStatus.PENDING:
            add(REASON_ACCEPTANCE_PENDING, SEVERITY_MEDIUM, "Acceptance is pending", ["acceptance", "order"])
        elif assessment.acceptance.status == AcceptanceStatus.REJECTED:
            add(REASON_ACCEPTANCE_REJECTED, SEVERITY_CRITICAL, "Acceptance was rejected", ["acceptance", "order"])

        if (
            assessment.logistics is not None
            and assessment.logistics.status in {LogisticsStatus.MISSING, LogisticsStatus.IN_TRANSIT}
            and assessment.acceptance is not None
            and assessment.acceptance.status in {AcceptanceStatus.PENDING, AcceptanceStatus.ACCEPTED}
        ):
            add(REASON_DATA_INCONSISTENT, SEVERITY_MEDIUM, "Acceptance status is ahead of logistics confirmation", ["logistics", "acceptance", "order"])

        contract = assessment.application.contract_check
        if not contract.assignment_allowed:
            add(REASON_CONTRACT_ASSIGNMENT_PROHIBITED, SEVERITY_CRITICAL, "Contract forbids receivable assignment", ["contract", "application"])
        elif contract.payment_term_days > self.contract_max_term_days:
            add(REASON_CONTRACT_PAYMENT_TERMS_RISK, SEVERITY_MEDIUM, "Payment term is too long", ["contract", "application"])
        elif contract.payment_term_days > self.contract_risk_term_days and not contract.has_dispute_clause:
            add(REASON_CONTRACT_PAYMENT_TERMS_RISK, SEVERITY_MEDIUM, "Payment term is long and dispute clause is missing", ["contract", "application"])

        if assessment.receivable.status == ReceivableStatus.FINANCED or assessment.receivable.financed_amount > 0:
            add(REASON_RECEIVABLE_DUPLICATE_FINANCING, SEVERITY_CRITICAL, "Receivable is already financed", ["receivable", "order", "application"])
        if assessment.receivable.status == ReceivableStatus.OVERDUE or assessment.receivable.due_date < assessment.application.submitted_at.date():
            add(REASON_RECEIVABLE_OVERDUE, SEVERITY_CRITICAL, "Receivable is overdue", ["receivable", "application"])
        if assessment.receivable.status == ReceivableStatus.DISPUTED:
            add(REASON_RECEIVABLE_DISPUTED, SEVERITY_CRITICAL, "Receivable is disputed", ["receivable", "application"])

        if assessment.receivable.order_id != assessment.application.order_id:
            add(REASON_DATA_INCONSISTENT, SEVERITY_CRITICAL, "Receivable order id does not match application", ["receivable", "order", "application"])

        if assessment.receivable.supplier_id != assessment.application.supplier_id or assessment.receivable.buyer_id != assessment.application.buyer_id:
            add(REASON_DATA_INCONSISTENT, SEVERITY_CRITICAL, "Receivable parties do not match application", ["receivable", "supplier", "buyer", "application"])

        if assessment.application.requested_amount > assessment.receivable.invoice_amount:
            add(REASON_DATA_INCONSISTENT, SEVERITY_CRITICAL, "Requested amount exceeds invoice amount", ["application", "receivable"])

        if assessment.supplier.historical_fulfillment_rate < self.min_auto_approve_fulfillment_rate:
            add(REASON_SUPPLIER_POOR_PERFORMANCE, SEVERITY_LOW, "Supplier fulfillment rate is below auto-approve threshold", ["supplier", "application"])
        elif assessment.supplier.historical_fulfillment_rate < self.poor_performance_review_rate or assessment.supplier.historical_default_count >= 2:
            add(REASON_SUPPLIER_POOR_PERFORMANCE, SEVERITY_LOW, "Supplier performance is weak", ["supplier", "application"])

        return self._dedupe_findings(findings)

    def _dedupe_findings(self, findings: Sequence[_Finding]) -> List[_Finding]:
        seen: set[tuple[str, str]] = set()
        deduped: List[_Finding] = []
        for finding in findings:
            key = (finding.reason_code, finding.message)
            if key in seen:
                continue
            seen.add(key)
            deduped.append(finding)
        return deduped

    def _build_decision(
        self,
        assessment: CreditAssessmentInput,
        evidence: Sequence[EvidenceRef],
        findings: Sequence[_Finding],
        trace_id: str | None = None,
    ) -> PrecheckDecision:
        final_trace_id = trace_id or self._build_trace_id(assessment)
        if not findings:
            reason_codes = [REASON_READY_FOR_APPROVAL]
            rule_hits = [
                RuleHit(
                    rule_code=REASON_READY_FOR_APPROVAL,
                    severity=SEVERITY_INFO,
                    message="All deterministic checks passed",
                    evidence_ids=self._evidence_ids(evidence),
                )
            ]
            decision = Decision.APPROVE_RECOMMENDED
        else:
            reason_codes = self._ordered_reason_codes(findings)
            rule_hits = [
                RuleHit(
                    rule_code=item.reason_code,
                    severity=item.severity,
                    message=item.message,
                    evidence_ids=list(item.evidence_ids),
                )
                for item in findings
            ]
            if any(item.reason_code in _FATAL_DECISION_CODES or item.severity in {SEVERITY_HIGH, SEVERITY_CRITICAL} for item in findings):
                decision = Decision.REJECTED
            else:
                decision = Decision.MANUAL_REVIEW_RECOMMENDED

        return PrecheckDecision(
            trace_id=final_trace_id,
            decision=decision,
            reason_codes=reason_codes,
            rule_hits=rule_hits,
            evidence=list(evidence),
            applied_at=assessment.application.submitted_at,
            summary=self._build_summary(decision, reason_codes),
        )

    def _ordered_reason_codes(self, findings: Sequence[_Finding]) -> List[str]:
        order = {
            SEVERITY_CRITICAL: 0,
            SEVERITY_HIGH: 1,
            SEVERITY_MEDIUM: 2,
            SEVERITY_LOW: 3,
            SEVERITY_INFO: 4,
        }
        indexed = list(enumerate(findings))
        indexed.sort(key=lambda item: (order.get(item[1].severity, 99), item[0]))
        ordered: List[str] = []
        for _, finding in indexed:
            if finding.reason_code not in ordered:
                ordered.append(finding.reason_code)
        return ordered

    def _evidence_ids(self, evidence: Sequence[EvidenceRef]) -> List[str]:
        return [item.source_type for item in evidence]

    def _build_summary(self, decision: Decision, reason_codes: Sequence[str]) -> str:
        if decision == Decision.APPROVE_RECOMMENDED:
            return "All deterministic checks passed; approve recommended."
        joined = ", ".join(reason_codes[:3])
        if decision == Decision.MANUAL_REVIEW_RECOMMENDED:
            return f"Manual review recommended due to: {joined}."
        return f"Reject recommended due to: {joined}."

    def _build_trace_id(self, assessment: CreditAssessmentInput) -> str:
        payload_json = json.dumps(assessment.model_dump(mode="json"), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        digest = sha1(payload_json.encode("utf-8")).hexdigest()[:16]
        return f"trace-{digest}"

    def _build_events(self, assessment: CreditAssessmentInput, decision: PrecheckDecision, findings: Sequence[_Finding]) -> List[AuditEvent]:
        return [
            AuditEvent(
                event_type="INPUT_CAPTURED",
                occurred_at=assessment.application.submitted_at,
                payload={"application_id": assessment.application.application_id, "trace_id": decision.trace_id},
            ),
            AuditEvent(
                event_type="RULE_EVALUATED",
                occurred_at=assessment.application.submitted_at,
                payload={"decision": decision.decision.value, "reason_codes": list(decision.reason_codes), "rule_count": len(findings)},
            ),
            AuditEvent(
                event_type="DECISION_FINALIZED",
                occurred_at=assessment.application.submitted_at,
                payload={"summary": decision.summary},
            ),
        ]
