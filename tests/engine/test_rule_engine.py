from __future__ import annotations

from datetime import date

import pytest

from credit_precheck.audit import read_audit_trace, replay_audit_trace, serialize_audit_trace, trace_to_dict, write_audit_trace
from credit_precheck.domain import AcceptanceStatus, Decision, LogisticsStatus, OrderStatus, ReceivableStatus
from credit_precheck.domain.reason_codes import (
    REASON_ACCEPTANCE_MISSING,
    REASON_ACCEPTANCE_PENDING,
    REASON_BLACKLISTED_BUYER,
    REASON_BLACKLISTED_SUPPLIER,
    REASON_CONTRACT_ASSIGNMENT_PROHIBITED,
    REASON_DATA_INCONSISTENT,
    REASON_LOGISTICS_EXCEPTION,
    REASON_LOGISTICS_MISSING,
    REASON_ORDER_STATUS_INVALID,
    REASON_RECEIVABLE_DUPLICATE_FINANCING,
    REASON_RECEIVABLE_OVERDUE,
    REASON_READY_FOR_APPROVAL,
)
from credit_precheck.engine import KnowledgeBase, PrecheckEngine

from tests.engine.support import (
    make_acceptance,
    make_application,
    make_assessment,
    make_buyer,
    make_knowledge_base,
    make_logistics,
    make_order,
    make_receivable,
    make_simulators,
    make_supplier,
)


def test_evaluate_adapter_returns_full_outcome():
    engine = PrecheckEngine()
    outcome = engine.evaluate(make_application(), make_simulators(), make_knowledge_base())

    assert outcome.decision.decision == Decision.APPROVE_RECOMMENDED
    assert outcome.decision.reason_codes == [REASON_READY_FOR_APPROVAL]
    assert outcome.external_snapshots["assessment"]["application"]["application_id"] == "APP-001"
    assert outcome.rag_citations == []
    assert len(outcome.events) == 3


def test_normal_case_approves_and_is_replayable():
    engine = PrecheckEngine()
    outcome = engine.evaluate_assessment(make_assessment())

    assert outcome.decision.decision == Decision.APPROVE_RECOMMENDED
    assert outcome.decision.reason_codes == [REASON_READY_FOR_APPROVAL]
    assert outcome.decision.rule_hits[0].rule_code == REASON_READY_FOR_APPROVAL
    assert outcome.decision.rule_hits[0].evidence_ids[0] == "application"

    replayed = replay_audit_trace(outcome, engine=engine)
    assert replayed.trace_id == outcome.trace_id
    assert replayed.decision.model_dump() == outcome.decision.model_dump()


@pytest.mark.parametrize(
    "kwargs, expected_decision, expected_reason",
    [
        ({"blacklisted_supplier_ids": ["SUP-001"]}, Decision.REJECTED, REASON_BLACKLISTED_SUPPLIER),
        ({"blacklisted_buyer_ids": ["BUY-001"]}, Decision.REJECTED, REASON_BLACKLISTED_BUYER),
        ({"order": make_order(status=OrderStatus.CANCELLED)}, Decision.REJECTED, REASON_ORDER_STATUS_INVALID),
        ({"logistics": None}, Decision.MANUAL_REVIEW_RECOMMENDED, REASON_LOGISTICS_MISSING),
        ({"logistics": make_logistics(status=LogisticsStatus.EXCEPTION)}, Decision.REJECTED, REASON_LOGISTICS_EXCEPTION),
        ({"acceptance": None}, Decision.MANUAL_REVIEW_RECOMMENDED, REASON_ACCEPTANCE_MISSING),
        ({"acceptance": make_acceptance(status=AcceptanceStatus.PENDING)}, Decision.MANUAL_REVIEW_RECOMMENDED, REASON_ACCEPTANCE_PENDING),
        ({"application": make_application(contract_check=make_application().contract_check.model_copy(update={"assignment_allowed": False}))}, Decision.REJECTED, REASON_CONTRACT_ASSIGNMENT_PROHIBITED),
        ({"receivable": make_receivable(status=ReceivableStatus.FINANCED, financed_amount=1000.0)}, Decision.REJECTED, REASON_RECEIVABLE_DUPLICATE_FINANCING),
        ({"receivable": make_receivable(status=ReceivableStatus.OVERDUE, due_date=date(2025, 4, 1))}, Decision.REJECTED, REASON_RECEIVABLE_OVERDUE),
        ({"receivable": make_receivable(buyer_id="BUY-999")}, Decision.REJECTED, REASON_DATA_INCONSISTENT),
    ],
)
def test_risk_matrix(kwargs, expected_decision, expected_reason):
    outcome = PrecheckEngine().evaluate_assessment(make_assessment(**kwargs))

    assert outcome.decision.decision == expected_decision
    assert expected_reason in outcome.decision.reason_codes
    assert any(hit.rule_code == expected_reason for hit in outcome.decision.rule_hits)
    assert all(hit.evidence_ids for hit in outcome.decision.rule_hits if hit.rule_code == expected_reason)


def test_rejection_overrides_manual_review():
    outcome = PrecheckEngine().evaluate_assessment(
        make_assessment(
            logistics=None,
            acceptance=None,
            receivable=make_receivable(status=ReceivableStatus.OVERDUE, due_date=date(2025, 4, 1)),
        )
    )

    assert outcome.decision.decision == Decision.REJECTED
    assert REASON_RECEIVABLE_OVERDUE in outcome.decision.reason_codes
    assert REASON_LOGISTICS_MISSING in outcome.decision.reason_codes
    assert REASON_ACCEPTANCE_MISSING in outcome.decision.reason_codes


def test_trace_round_trip_via_store_helpers(tmp_path):
    outcome = PrecheckEngine().evaluate_assessment(make_assessment())

    payload = serialize_audit_trace(outcome)
    assert '"trace_id"' in payload
    assert trace_to_dict(outcome)["decision"]["decision"] == Decision.APPROVE_RECOMMENDED.value

    path = write_audit_trace(outcome, tmp_path / "trace.json")
    loaded = read_audit_trace(path)
    assert loaded.trace_id == outcome.trace_id
    assert loaded.decision.model_dump() == outcome.decision.model_dump()
