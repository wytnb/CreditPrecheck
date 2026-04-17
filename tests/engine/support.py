from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from credit_precheck.domain import (
    AcceptanceRecord,
    AcceptanceStatus,
    BuyerProfile,
    ContractClauseCheck,
    FinancingApplication,
    LogisticsRecord,
    LogisticsStatus,
    OrderRecord,
    OrderStatus,
    ReceivableRecord,
    ReceivableStatus,
    SupplierProfile,
    SupplierTier,
)
from credit_precheck.engine import CreditAssessmentInput, KnowledgeBase, PrecheckSimulators

BASE_TIME = datetime(2025, 4, 17, 9, 0, tzinfo=timezone.utc)


def make_supplier(**overrides) -> SupplierProfile:
    data = dict(
        supplier_id="SUP-001",
        supplier_name="Supplier A",
        tier=SupplierTier.STANDARD,
        historical_fulfillment_rate=0.95,
        historical_default_count=0,
        active_since=date(2021, 1, 1),
    )
    data.update(overrides)
    return SupplierProfile(**data)


def make_buyer(**overrides) -> BuyerProfile:
    data = dict(
        buyer_id="BUY-001",
        buyer_name="Buyer A",
        credit_rating="AAA",
        registered_since=date(2018, 1, 1),
    )
    data.update(overrides)
    return BuyerProfile(**data)


def make_order(**overrides) -> OrderRecord:
    data = dict(
        order_id="ORD-001",
        supplier_id="SUP-001",
        buyer_id="BUY-001",
        order_amount=100000.0,
        order_date=date(2025, 4, 1),
        status=OrderStatus.CONFIRMED,
        is_authentic=True,
    )
    data.update(overrides)
    return OrderRecord(**data)


def make_logistics(**overrides) -> LogisticsRecord:
    data = dict(
        shipment_id="SHP-001",
        order_id="ORD-001",
        status=LogisticsStatus.DELIVERED,
        carrier_name="Carrier A",
        last_event_at=BASE_TIME - timedelta(days=1),
        signed_at=BASE_TIME - timedelta(days=1),
        consignee_name="Buyer A",
    )
    data.update(overrides)
    return LogisticsRecord(**data)


def make_acceptance(**overrides) -> AcceptanceRecord:
    data = dict(
        acceptance_id="ACC-001",
        order_id="ORD-001",
        status=AcceptanceStatus.ACCEPTED,
        accepted_at=BASE_TIME - timedelta(hours=3),
        notes="Accepted",
    )
    data.update(overrides)
    return AcceptanceRecord(**data)


def make_receivable(**overrides) -> ReceivableRecord:
    data = dict(
        receivable_id="REC-001",
        order_id="ORD-001",
        supplier_id="SUP-001",
        buyer_id="BUY-001",
        invoice_amount=100000.0,
        due_date=date(2025, 6, 30),
        status=ReceivableStatus.OPEN,
        financed_amount=0.0,
    )
    data.update(overrides)
    return ReceivableRecord(**data)


def make_application(**overrides) -> FinancingApplication:
    contract = overrides.pop(
        "contract_check",
        ContractClauseCheck(
            contract_id="CON-001",
            assignment_allowed=True,
            payment_term_days=45,
            has_dispute_clause=True,
            notes="Standard",
        ),
    )
    data = dict(
        application_id="APP-001",
        supplier_id="SUP-001",
        buyer_id="BUY-001",
        order_id="ORD-001",
        shipment_id="SHP-001",
        receivable_id="REC-001",
        requested_amount=90000.0,
        submitted_at=BASE_TIME,
        contract_check=contract,
    )
    data.update(overrides)
    return FinancingApplication(**data)


def make_simulators(**overrides) -> PrecheckSimulators:
    data = dict(
        supplier=make_supplier(),
        buyer=make_buyer(),
        order=make_order(),
        receivable=make_receivable(),
        logistics=make_logistics(),
        acceptance=make_acceptance(),
        blacklisted_supplier_ids=[],
        blacklisted_buyer_ids=[],
        snapshots={"source": "test"},
    )
    data.update(overrides)
    return PrecheckSimulators(**data)


def make_knowledge_base(**overrides) -> KnowledgeBase:
    data = dict(rag_citations=[], agent_summaries=[], snapshots={"source": "test-kb"})
    data.update(overrides)
    return KnowledgeBase(**data)


def make_assessment(**overrides) -> CreditAssessmentInput:
    data = dict(
        application=make_application(),
        supplier=make_supplier(),
        buyer=make_buyer(),
        order=make_order(),
        logistics=make_logistics(),
        acceptance=make_acceptance(),
        receivable=make_receivable(),
        blacklisted_supplier_ids=[],
        blacklisted_buyer_ids=[],
        rag_citations=[],
        agent_summaries=[],
    )
    data.update(overrides)
    return CreditAssessmentInput(**data)
