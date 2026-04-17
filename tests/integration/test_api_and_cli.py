from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient
from typer.testing import CliRunner

from credit_precheck.api.app import create_app
from credit_precheck.cli import app as cli_app
from credit_precheck.regression import evaluate_case


ROOT = Path(__file__).resolve().parents[2]
SEED_APPLICATIONS = ROOT / "datasets" / "seed" / "applications.jsonl"
REGRESSION_CASE = ROOT / "datasets" / "regression" / "case-01.json"


def test_api_round_trip() -> None:
    application = json.loads(SEED_APPLICATIONS.read_text(encoding="utf-8").splitlines()[0])
    client = TestClient(create_app())

    create_response = client.post("/api/v1/prechecks", json=application)
    assert create_response.status_code == 200
    decision = create_response.json()
    assert "trace_id" in decision

    decision_response = client.get(f"/api/v1/prechecks/{decision['trace_id']}")
    assert decision_response.status_code == 200
    assert decision_response.json()["trace_id"] == decision["trace_id"]

    audit_response = client.get(f"/api/v1/audit/{decision['trace_id']}")
    assert audit_response.status_code == 200
    assert audit_response.json()["trace_id"] == decision["trace_id"]

    replay_response = client.post(f"/api/v1/audit/{decision['trace_id']}/replay")
    assert replay_response.status_code == 200
    assert replay_response.json()["trace_id"] == decision["trace_id"]


def test_cli_run_and_replay(tmp_path: Path) -> None:
    runner = CliRunner()
    application = json.loads(SEED_APPLICATIONS.read_text(encoding="utf-8").splitlines()[0])
    application_path = tmp_path / "application.json"
    application_path.write_text(json.dumps(application, ensure_ascii=False), encoding="utf-8")

    run_result = runner.invoke(cli_app, ["run", "--application", str(application_path)])
    assert run_result.exit_code == 0
    decision = json.loads(run_result.stdout)
    assert "trace_id" in decision

    replay_result = runner.invoke(cli_app, ["replay", "--trace-id", decision["trace_id"]])
    assert replay_result.exit_code == 0
    replay_payload = json.loads(replay_result.stdout)
    assert replay_payload["trace_id"] == decision["trace_id"]


def test_regression_case_smoke() -> None:
    result = evaluate_case(REGRESSION_CASE)
    assert result.passed, result.failures

