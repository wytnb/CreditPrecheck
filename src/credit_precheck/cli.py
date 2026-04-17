from __future__ import annotations

import json
from pathlib import Path
from typing import List

import typer

from .config import AUDIT_DIR, REGRESSION_DIR
from .domain import FinancingApplication
from .regression import evaluate_case
from .service import build_container, replay_trace, run_precheck


app = typer.Typer(help="CreditPrecheck command line interface")


@app.command("run")
def run_command(application: Path = typer.Option(..., "--application", exists=True, dir_okay=False, readable=True)) -> None:
    payload = json.loads(application.read_text(encoding="utf-8"))
    trace = run_precheck(FinancingApplication.model_validate(payload), build_container())
    typer.echo(json.dumps(trace.decision.model_dump(mode="json"), ensure_ascii=False, indent=2))


@app.command("replay")
def replay_command(trace_id: str = typer.Option(..., "--trace-id")) -> None:
    trace = replay_trace(trace_id, build_container())
    typer.echo(json.dumps(trace.model_dump(mode="json"), ensure_ascii=False, indent=2))


@app.command("seed-data")
def seed_data_command() -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    typer.echo("Seed data is committed under datasets/seed and audit directory is ready.")


@app.command("eval-regression")
def eval_regression_command() -> None:
    failures: List[str] = []
    for case_file in sorted(REGRESSION_DIR.glob("case-*.json")):
        result = evaluate_case(case_file)
        if not result.passed:
            failures.append(result.case_id)
    if failures:
        raise typer.Exit(code=_emit_failures(failures))
    typer.echo("All regression cases passed.")


def _emit_failures(failures: List[str]) -> int:
    typer.echo(json.dumps({"failed_cases": failures}, ensure_ascii=False, indent=2))
    return 1


if __name__ == "__main__":
    app()
