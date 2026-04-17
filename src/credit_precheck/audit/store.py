from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from credit_precheck.domain import AuditTrace
from credit_precheck.engine.service import CreditAssessmentInput, PrecheckEngine


class AuditStore:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)

    def path_for(self, trace_id: str) -> Path:
        return self.root / f"{trace_id}.json"

    def trace_to_dict(self, trace: AuditTrace) -> dict[str, Any]:
        return trace.model_dump(mode="json")

    def serialize(self, trace: AuditTrace, *, indent: int | None = 2) -> str:
        return json.dumps(self.trace_to_dict(trace), ensure_ascii=False, indent=indent, sort_keys=True)

    def deserialize(self, payload: str | bytes) -> AuditTrace:
        if isinstance(payload, bytes):
            payload = payload.decode("utf-8")
        return AuditTrace.model_validate_json(payload)

    def write(self, trace: AuditTrace, path: str | Path | None = None) -> Path:
        destination = Path(path) if path is not None else self.path_for(trace.trace_id)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(self.serialize(trace), encoding="utf-8")
        return destination

    def read(self, path_or_trace_id: str | Path) -> AuditTrace:
        source = Path(path_or_trace_id)
        if source.suffix != ".json" and not source.exists():
            source = self.path_for(str(path_or_trace_id))
        return self.deserialize(source.read_text(encoding="utf-8"))

    def replay(self, trace_or_path: AuditTrace | str | Path, engine: PrecheckEngine | None = None) -> AuditTrace:
        trace = trace_or_path if isinstance(trace_or_path, AuditTrace) else self.read(trace_or_path)
        assessment_payload = trace.external_snapshots.get("assessment")
        if assessment_payload is None:
            raise ValueError("Audit trace does not contain an assessment snapshot for replay.")
        assessment = CreditAssessmentInput.model_validate(assessment_payload)
        return (engine or PrecheckEngine()).evaluate_assessment(
            assessment,
            trace_id=trace.trace_id,
            simulator_snapshots=trace.external_snapshots.get("simulators", {}),
            knowledge_snapshots=trace.external_snapshots.get("knowledge_base", {}),
        )


def trace_to_dict(trace: AuditTrace) -> dict[str, Any]:
    return AuditStore(".").trace_to_dict(trace)


def serialize_audit_trace(trace: AuditTrace, *, indent: int | None = 2) -> str:
    return AuditStore(".").serialize(trace, indent=indent)


def deserialize_audit_trace(payload: str | bytes) -> AuditTrace:
    return AuditStore(".").deserialize(payload)


def write_audit_trace(trace: AuditTrace, path: str | Path) -> Path:
    return AuditStore(".").write(trace, path)


def read_audit_trace(path: str | Path) -> AuditTrace:
    return AuditStore(".").read(path)


def replay_audit_trace(trace: AuditTrace | str | Path, engine: PrecheckEngine | None = None) -> AuditTrace:
    return AuditStore(".").replay(trace, engine=engine)
