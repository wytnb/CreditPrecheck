from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import yaml

from .config import AUDIT_DIR, ROOT_DIR
from .domain import AuditTrace, EvidenceRef, FinancingApplication
from .knowledge import KnowledgeBase


@dataclass
class ServiceContainer:
    simulators: Any
    engine: Any
    audit_store: Any
    knowledge_base: KnowledgeBase


def build_container() -> ServiceContainer:
    from .audit.store import AuditStore
    from .engine.service import PrecheckEngine
    from .simulators.service import build_simulator_bundle

    return ServiceContainer(
        simulators=build_simulator_bundle(),
        engine=PrecheckEngine(),
        audit_store=AuditStore(AUDIT_DIR),
        knowledge_base=KnowledgeBase.load(),
    )


def run_precheck(application: FinancingApplication, container: ServiceContainer | None = None) -> AuditTrace:
    services = container or build_container()
    simulator_payload = _build_engine_simulators(application, services.simulators)
    knowledge_payload = _build_engine_knowledge(application, simulator_payload, services.knowledge_base)
    trace = services.engine.evaluate(
        application,
        simulator_payload,
        knowledge_payload,
    )
    services.audit_store.write(trace)
    return trace


def get_trace(trace_id: str, container: ServiceContainer | None = None) -> AuditTrace:
    services = container or build_container()
    return services.audit_store.read(trace_id)


def replay_trace(trace_id: str, container: ServiceContainer | None = None) -> AuditTrace:
    services = container or build_container()
    replayed = services.audit_store.replay(trace_id, engine=services.engine)
    services.audit_store.write(replayed)
    return replayed


def _build_engine_simulators(application: FinancingApplication, bundle: Any) -> Any:
    from .engine.service import PrecheckSimulators

    supplier = bundle.get_supplier(application.supplier_id)
    buyer = bundle.get_buyer(application.buyer_id)
    order = bundle.get_order(application.order_id)
    receivable = bundle.get_receivable(application.receivable_id)
    logistics = bundle.find_logistics(application.shipment_id)
    acceptance = bundle.find_acceptance_by_order(application.order_id)
    blacklisted_supplier_ids = [application.supplier_id] if bundle.find_blacklist_entry(application.supplier_id) else []
    blacklisted_buyer_ids = [application.buyer_id] if bundle.find_blacklist_entry(application.buyer_id) else []

    snapshots = {
        "supplier": supplier.model_dump(mode="json"),
        "buyer": buyer.model_dump(mode="json"),
        "order": order.model_dump(mode="json"),
        "receivable": receivable.model_dump(mode="json"),
        "logistics": logistics.model_dump(mode="json") if logistics else None,
        "acceptance": acceptance.model_dump(mode="json") if acceptance else None,
        "blacklist_hits": [
            item.model_dump(mode="json")
            for item in (
                bundle.find_blacklist_entry(application.supplier_id),
                bundle.find_blacklist_entry(application.buyer_id),
            )
            if item is not None
        ],
    }

    return PrecheckSimulators(
        supplier=supplier,
        buyer=buyer,
        order=order,
        receivable=receivable,
        logistics=logistics,
        acceptance=acceptance,
        blacklisted_supplier_ids=blacklisted_supplier_ids,
        blacklisted_buyer_ids=blacklisted_buyer_ids,
        snapshots=snapshots,
    )


def _build_engine_knowledge(application: FinancingApplication, simulators: Any, knowledge_base: KnowledgeBase) -> Any:
    from .engine.service import KnowledgeBase as EngineKnowledgeBase

    reason_hints = []
    if simulators.blacklisted_supplier_ids or simulators.blacklisted_buyer_ids:
        reason_hints.append("BLACKLIST_POLICY")
    if not application.contract_check.assignment_allowed or application.contract_check.payment_term_days > 60:
        reason_hints.append("CONTRACT_POLICY")
    reason_hints.append("APPROVAL_POLICY")

    citations = knowledge_base.citations_for(reason_hints, application.contract_check)
    if not citations:
        citations = [
            EvidenceRef(
                source_type="rag_document",
                source_id=item["doc_id"],
                summary=item["title"],
                excerpt=item["summary"],
            )
            for item in knowledge_base.list_documents()
        ]

    return EngineKnowledgeBase(
        rag_citations=citations,
        agent_summaries=_load_agent_summaries(),
        snapshots={"knowledge_manifest": knowledge_base.list_documents()},
    )


def _load_agent_summaries() -> list[dict[str, Any]]:
    summaries: list[dict[str, Any]] = []
    agents_dir = ROOT_DIR / "dify" / "agents"
    for path in sorted(agents_dir.glob("*.yml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        summaries.append(
            {
                "agent_id": data.get("agent_id"),
                "role": data.get("role"),
                "display_name": data.get("display_name"),
                "status": "configured",
            }
        )
    return summaries
