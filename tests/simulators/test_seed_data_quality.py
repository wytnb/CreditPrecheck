from __future__ import annotations

from collections import Counter

from credit_precheck.simulators import build_simulator_bundle


def test_seed_data_covers_normal_and_multiple_anomaly_paths():
    bundle = build_simulator_bundle()
    applications = bundle.list_applications()
    assert len(applications) >= 6

    orders = Counter(bundle.get_order(app.order_id).status.value for app in applications)
    logistics = Counter(bundle.get_logistics(app.shipment_id).status.value for app in applications)
    acceptances = Counter(bundle.get_acceptance_by_order(app.order_id).status.value for app in applications)
    receivables = Counter(bundle.get_receivable(app.receivable_id).status.value for app in applications)

    assert orders["CONFIRMED"] >= 5
    assert logistics["MISSING"] >= 1
    assert logistics["EXCEPTION"] >= 1
    assert acceptances["ACCEPTED"] >= 2
    assert acceptances["PENDING"] >= 1
    assert acceptances["REJECTED"] >= 1
    assert receivables["OVERDUE"] >= 1
    assert receivables["FINANCED"] >= 1
    assert bundle.get_blacklist_entry("SUP-003").entity_type == "SUPPLIER"
    assert bundle.get_blacklist_entry("BUY-003").entity_type == "BUYER"


def test_seed_application_ids_map_to_consistent_entities():
    bundle = build_simulator_bundle()
    for application in bundle.list_applications():
        order = bundle.get_order(application.order_id)
        logistics = bundle.get_logistics(application.shipment_id)
        acceptance = bundle.get_acceptance_by_order(application.order_id)
        receivable = bundle.get_receivable(application.receivable_id)

        assert order.supplier_id == application.supplier_id
        assert order.buyer_id == application.buyer_id
        assert logistics.order_id == order.order_id
        assert acceptance.order_id == order.order_id
        assert receivable.order_id == order.order_id

