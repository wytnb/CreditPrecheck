from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from .enums import AcceptanceStatus, Decision, LogisticsStatus, OrderStatus, ReceivableStatus, SupplierTier


class SupplierProfile(BaseModel):
    supplier_id: str
    supplier_name: str
    tier: SupplierTier
    historical_fulfillment_rate: float = Field(ge=0, le=1)
    historical_default_count: int = Field(ge=0)
    active_since: date


class BuyerProfile(BaseModel):
    buyer_id: str
    buyer_name: str
    credit_rating: str
    registered_since: date


class OrderRecord(BaseModel):
    order_id: str
    supplier_id: str
    buyer_id: str
    order_amount: float = Field(gt=0)
    order_date: date
    status: OrderStatus
    is_authentic: bool = True


class LogisticsRecord(BaseModel):
    shipment_id: str
    order_id: str
    status: LogisticsStatus
    carrier_name: str
    last_event_at: datetime
    signed_at: Optional[datetime] = None
    consignee_name: Optional[str] = None


class AcceptanceRecord(BaseModel):
    acceptance_id: str
    order_id: str
    status: AcceptanceStatus
    accepted_at: Optional[datetime] = None
    notes: Optional[str] = None


class ReceivableRecord(BaseModel):
    receivable_id: str
    order_id: str
    supplier_id: str
    buyer_id: str
    invoice_amount: float = Field(gt=0)
    due_date: date
    status: ReceivableStatus
    financed_amount: float = Field(ge=0, default=0)


class ContractClauseCheck(BaseModel):
    contract_id: str
    assignment_allowed: bool
    payment_term_days: int = Field(gt=0)
    has_dispute_clause: bool = False
    notes: Optional[str] = None


class FinancingApplication(BaseModel):
    application_id: str
    supplier_id: str
    buyer_id: str
    order_id: str
    shipment_id: str
    receivable_id: str
    requested_amount: float = Field(gt=0)
    submitted_at: datetime
    contract_check: ContractClauseCheck


class EvidenceRef(BaseModel):
    source_type: str
    source_id: str
    summary: str
    excerpt: Optional[str] = None


class RuleHit(BaseModel):
    rule_code: str
    severity: str
    message: str
    evidence_ids: List[str] = Field(default_factory=list)


class PrecheckDecision(BaseModel):
    trace_id: str
    decision: Decision
    reason_codes: List[str]
    rule_hits: List[RuleHit]
    evidence: List[EvidenceRef]
    applied_at: datetime
    summary: str


class AuditEvent(BaseModel):
    event_type: str
    occurred_at: datetime
    payload: Dict[str, Any]


class AuditTrace(BaseModel):
    trace_id: str
    application: FinancingApplication
    decision: PrecheckDecision
    external_snapshots: Dict[str, Any]
    rag_citations: List[EvidenceRef]
    agent_summaries: List[Dict[str, Any]]
    events: List[AuditEvent]
    version: str = "0.1.0"

