from __future__ import annotations

from credit_precheck.audit import AuditStore
from credit_precheck.domain import Decision
from credit_precheck.engine import PrecheckEngine

from tests.engine.support import make_assessment


def test_audit_store_can_write_read_and_replay(tmp_path):
    store = AuditStore(tmp_path)
    outcome = PrecheckEngine().evaluate_assessment(make_assessment())

    path = store.write(outcome)
    loaded = store.read(path)
    replayed = store.replay(loaded)

    assert path.exists()
    assert loaded.trace_id == outcome.trace_id
    assert replayed.decision.decision == Decision.APPROVE_RECOMMENDED
    assert replayed.decision.model_dump() == outcome.decision.model_dump()
