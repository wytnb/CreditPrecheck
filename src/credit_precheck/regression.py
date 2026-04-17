from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .domain import (
    AcceptanceRecord,
    BuyerProfile,
    ContractClauseCheck,
    EvidenceRef,
    FinancingApplication,
    LogisticsRecord,
    OrderRecord,
    ReceivableRecord,
    SupplierProfile,
)
from .engine.service import CreditAssessmentInput, KnowledgeBase, PrecheckEngine


@dataclass
class RegressionResult:
    case_id: str
    trace_id: str
    passed: bool
    failures: list[str]


def evaluate_case(case_path: Path) -> RegressionResult:
    case = json.loads(case_path.read_text(encoding="utf-8"))
    assessment = _build_assessment(case)
    trace = PrecheckEngine().evaluate_assessment(assessment)

    failures: list[str] = []
    expected = case["expected"]

    if trace.decision.decision.value != expected["decision"]:
        failures.append(f"decision mismatch: expected {expected['decision']} got {trace.decision.decision.value}")

    actual_reason_codes = set(trace.decision.reason_codes)
    missing_codes = [code for code in expected["reason_codes"] if code not in actual_reason_codes]
    if missing_codes:
        failures.append(f"missing reason codes: {', '.join(missing_codes)}")

    for predicate in expected["evidence_sources"]:
        if not _matches_evidence(trace.decision.evidence, predicate):
            failures.append(
                "evidence predicate failed for "
                f"{predicate['source_type']}:{predicate['source_id']} {predicate['field']} {predicate['operator']}"
            )

    return RegressionResult(
        case_id=case["case_id"],
        trace_id=trace.trace_id,
        passed=not failures,
        failures=failures,
    )


def _build_assessment(case: dict[str, Any]) -> CreditAssessmentInput:
    fixtures = case["fixtures"]
    return CreditAssessmentInput(
        application=FinancingApplication.model_validate(case["application"]),
        supplier=SupplierProfile.model_validate(fixtures["supplier_profile"]),
        buyer=BuyerProfile.model_validate(fixtures["buyer_profile"]),
        order=OrderRecord.model_validate(fixtures["order_record"]),
        logistics=LogisticsRecord.model_validate(fixtures["logistics_record"]) if fixtures.get("logistics_record") else None,
        acceptance=AcceptanceRecord.model_validate(fixtures["acceptance_record"]) if fixtures.get("acceptance_record") else None,
        receivable=ReceivableRecord.model_validate(fixtures["receivable_record"]),
        blacklisted_supplier_ids=_blacklist_ids(fixtures.get("blacklist_entries") or fixtures.get("blacklist_entry"), "supplier"),
        blacklisted_buyer_ids=_blacklist_ids(fixtures.get("blacklist_entries") or fixtures.get("blacklist_entry"), "buyer"),
        rag_citations=[],
        agent_summaries=[],
    )


def _blacklist_ids(entries: list[dict[str, Any]] | None, entity_type: str) -> list[str]:
    if entries is None:
        return []
    if isinstance(entries, dict):
        entries = [entries]
    ids: list[str] = []
    for entry in entries:
        if entry.get("entity_type", "").lower() == entity_type.lower():
            ids.append(entry["entity_id"])
    return ids


def _matches_evidence(evidence: list[EvidenceRef], predicate: dict[str, Any]) -> bool:
    target = None
    for item in evidence:
        if item.source_type == predicate["source_type"] and item.source_id == predicate["source_id"]:
            target = item
            break
    if target is None:
        return False

    payload = _coerce_payload(target)
    value = payload.get(predicate["field"])
    expected = predicate["expected"]
    operator = predicate["operator"]

    if operator == "eq":
        return value == expected
    if operator == "ne":
        return value != expected
    if operator == "gt":
        return value > expected
    if operator == "gte":
        return value >= expected
    if operator == "lt":
        return value < expected
    if operator == "lte":
        return value <= expected
    if operator == "contains":
        return expected in value
    if operator == "not_null":
        return value is not None
    return False


def _coerce_payload(evidence: EvidenceRef) -> dict[str, Any]:
    if evidence.excerpt is None:
        return {}
    try:
        payload = json.loads(evidence.excerpt)
    except json.JSONDecodeError:
        return {}
    return payload if isinstance(payload, dict) else {}
