from __future__ import annotations

import json
from pathlib import Path

import pytest

from credit_precheck.domain.enums import Decision
from credit_precheck.domain.models import FinancingApplication
from credit_precheck.domain.reason_codes import ALL_REASON_CODES


ROOT = Path(__file__).resolve().parents[2]
DATASET_ROOT = ROOT / "datasets" / "regression"
ALLOWED_OPERATORS = {"eq", "ne", "gt", "gte", "lt", "lte", "contains", "not_null"}


@pytest.fixture(scope="module")
def case_paths() -> list[Path]:
    paths = sorted(
        path
        for path in DATASET_ROOT.glob("case-*.json")
        if path.is_file()
    )
    assert len(paths) == 9
    return paths


@pytest.fixture(scope="module")
def regression_cases(case_paths: list[Path]) -> list[dict]:
    return [json.loads(path.read_text(encoding="utf-8")) for path in case_paths]


def test_cases_have_required_shape(case_paths: list[Path], regression_cases: list[dict]) -> None:
    assert len(case_paths) == 9

    seen_ids: set[str] = set()
    observed_decisions: set[str] = set()

    for case, path in zip(regression_cases, case_paths):
        assert path.name.startswith("case-")
        assert case["case_id"]
        assert case["description"]
        assert "application" in case
        assert "expected" in case

        application = FinancingApplication.model_validate(case["application"])
        assert application.application_id == case["application"]["application_id"]

        expected = case["expected"]
        observed_decisions.add(expected["decision"])
        assert expected["decision"] in {item.value for item in Decision}

        reason_codes = expected["reason_codes"]
        assert reason_codes
        assert set(reason_codes).issubset(set(ALL_REASON_CODES))

        evidence_sources = expected["evidence_sources"]
        assert evidence_sources
        for evidence in evidence_sources:
            assert evidence["source_type"]
            assert evidence["source_id"]
            assert evidence["field"]
            assert evidence["operator"] in ALLOWED_OPERATORS
            assert "expected" in evidence
            assert evidence["note"]

        assert case["case_id"] not in seen_ids
        seen_ids.add(case["case_id"])

    assert observed_decisions == {item.value for item in Decision}


def test_evidence_sources_reference_case_fixtures(regression_cases: list[dict]) -> None:
    for case in regression_cases:
        fixture_ids = {
            case["application"]["application_id"],
            case["application"]["order_id"],
            case["application"]["shipment_id"],
            case["application"]["receivable_id"],
            case["application"]["contract_check"]["contract_id"],
        }

        for fixture in case.get("fixtures", {}).values():
            if isinstance(fixture, dict):
                for key in (
                    "supplier_id",
                    "buyer_id",
                    "order_id",
                    "shipment_id",
                    "acceptance_id",
                    "receivable_id",
                    "contract_id",
                    "entity_id",
                ):
                    if key in fixture:
                        fixture_ids.add(fixture[key])

        for evidence in case["expected"]["evidence_sources"]:
            assert evidence["source_id"] in fixture_ids


def test_case_files_are_traversable_by_glob(case_paths: list[Path]) -> None:
    expected_names = {
        "case-01.json",
        "case-02.json",
        "case-03.json",
        "case-04.json",
        "case-05.json",
        "case-06.json",
        "case-07.json",
        "case-08.json",
        "case-09.json",
    }
    assert {path.name for path in case_paths} == expected_names
