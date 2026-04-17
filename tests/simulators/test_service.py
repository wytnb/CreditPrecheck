from __future__ import annotations

import pytest

from credit_precheck.simulators import SimulatorRecordNotFound, build_simulator_bundle


@pytest.fixture(scope="module")
def bundle():
    return build_simulator_bundle()


def test_bundle_loads_frozen_seed_catalog(bundle):
    assert bundle.catalog.version == "1.0.0"
    assert bundle.get_supplier("SUP-001").supplier_name == "Alpha Components Ltd"
    assert bundle.get_buyer("BUY-001").buyer_name == "Horizon Retail Group"


def test_bundle_exposes_required_lookup_methods(bundle):
    order = bundle.get_order("ORD-001")
    logistics = bundle.get_logistics("SHP-001")
    acceptance = bundle.get_acceptance_by_order("ORD-001")
    receivable = bundle.get_receivable("REC-001")
    blacklist = bundle.get_blacklist_entry("SUP-003")

    assert order.order_id == "ORD-001"
    assert order.is_authentic is True
    assert logistics.order_id == "ORD-001"
    assert logistics.status.value == "DELIVERED"
    assert acceptance.status.value == "ACCEPTED"
    assert receivable.status.value == "OPEN"
    assert blacklist.entity_type == "SUPPLIER"


def test_bundle_supports_order_based_reverse_lookups(bundle):
    assert bundle.get_logistics_by_order("ORD-002").shipment_id == "SHP-002"
    assert bundle.get_receivable_by_order("ORD-005").receivable_id == "REC-005"


def test_bundle_returns_copy_and_handles_missing_records(bundle):
    order = bundle.get_order("ORD-001")
    order.status = "CANCELLED"

    assert bundle.get_order("ORD-001").status.value == "CONFIRMED"
    assert bundle.find_order("DOES-NOT-EXIST") is None

    with pytest.raises(SimulatorRecordNotFound):
        bundle.get_blacklist_entry("UNKNOWN-ENTITY")


def test_application_snapshot_is_deterministic(bundle):
    snapshot = bundle.snapshot_for_application("APP-005")

    assert snapshot["application"]["application_id"] == "APP-005"
    assert snapshot["order"]["is_authentic"] is False
    assert snapshot["receivable"]["status"] == "FINANCED"
    assert snapshot["blacklist_hits"][0]["entity_id"] == "SUP-003"

