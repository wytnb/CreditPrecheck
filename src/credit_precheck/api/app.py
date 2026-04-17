from __future__ import annotations

from fastapi import FastAPI, HTTPException

from ..domain import FinancingApplication
from ..service import build_container, get_trace, replay_trace, run_precheck


def create_app() -> FastAPI:
    app = FastAPI(title="CreditPrecheck", version="0.1.0")
    container = build_container()

    @app.post("/api/v1/prechecks")
    def create_precheck(application: FinancingApplication) -> dict:
        try:
            trace = run_precheck(application, container)
        except (FileNotFoundError, KeyError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return trace.decision.model_dump(mode="json")

    @app.get("/api/v1/prechecks/{trace_id}")
    def get_precheck(trace_id: str) -> dict:
        try:
            trace = get_trace(trace_id, container)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return trace.decision.model_dump(mode="json")

    @app.get("/api/v1/audit/{trace_id}")
    def get_audit(trace_id: str) -> dict:
        try:
            trace = get_trace(trace_id, container)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return trace.model_dump(mode="json")

    @app.post("/api/v1/audit/{trace_id}/replay")
    def replay_audit(trace_id: str) -> dict:
        try:
            replayed = replay_trace(trace_id, container)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return replayed.model_dump(mode="json")

    @app.get("/api/v1/sim/orders/{order_id}")
    def get_order(order_id: str) -> dict:
        return _find_or_404(container.simulators, "order", order_id)

    @app.get("/api/v1/sim/logistics/{shipment_id}")
    def get_logistics(shipment_id: str) -> dict:
        return _find_or_404(container.simulators, "logistics", shipment_id)

    @app.get("/api/v1/sim/receivables/{receivable_id}")
    def get_receivable(receivable_id: str) -> dict:
        return _find_or_404(container.simulators, "receivable", receivable_id)

    @app.get("/api/v1/sim/blacklist/{entity_id}")
    def get_blacklist(entity_id: str) -> dict:
        return _find_or_404(container.simulators, "blacklist", entity_id)

    return app


def _dump_or_404(entity: object, identifier: str) -> dict:
    if entity is None:
        raise HTTPException(status_code=404, detail=f"{identifier} was not found")
    if hasattr(entity, "model_dump"):
        return entity.model_dump(mode="json")
    if isinstance(entity, dict):
        return entity
    return {"value": str(entity)}


def _find_or_404(simulators: object, resource: str, identifier: str) -> dict:
    find_method_name = {
        "order": "find_order",
        "logistics": "find_logistics",
        "receivable": "find_receivable",
        "blacklist": "find_blacklist_entry",
    }[resource]
    entity = getattr(simulators, find_method_name)(identifier)
    return _dump_or_404(entity, identifier)
