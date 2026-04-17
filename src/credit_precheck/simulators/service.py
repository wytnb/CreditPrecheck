from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, TypeVar

from pydantic import BaseModel, Field

from credit_precheck.config import SEED_DIR
from credit_precheck.domain import (
    AcceptanceRecord,
    BuyerProfile,
    FinancingApplication,
    LogisticsRecord,
    OrderRecord,
    ReceivableRecord,
    SupplierProfile,
)

T = TypeVar("T", bound=BaseModel)


class SimulatorRecordNotFound(KeyError):
    """Raised when a simulator record cannot be resolved by its identifier."""


class SeedCatalog(BaseModel):
    version: str = "1.0.0"
    description: str = "Seed catalog for the local simulator bundle."
    files: Dict[str, str]


class BlacklistEntry(BaseModel):
    entity_id: str
    entity_type: str
    entity_name: str
    reason_code: str
    listed_at: date
    status: str = "ACTIVE"
    expires_at: Optional[date] = None
    notes: Optional[str] = None


class SimulatorApplication(FinancingApplication):
    """Alias model for seed applications.

    The simulator keeps applications on disk in the same shape as the frozen
    domain model so the main thread can consume them without translation.
    """


@dataclass
class SimulatorBundle:
    root_dir: Path
    catalog: SeedCatalog
    suppliers: Mapping[str, SupplierProfile]
    buyers: Mapping[str, BuyerProfile]
    orders: Mapping[str, OrderRecord]
    logistics_by_shipment: Mapping[str, LogisticsRecord]
    logistics_by_order: Mapping[str, LogisticsRecord]
    acceptances_by_order: Mapping[str, AcceptanceRecord]
    receivables_by_id: Mapping[str, ReceivableRecord]
    receivables_by_order: Mapping[str, ReceivableRecord]
    blacklist_by_entity: Mapping[str, BlacklistEntry]
    applications: Mapping[str, SimulatorApplication]

    def get_supplier(self, supplier_id: str) -> SupplierProfile:
        return self._get(self.suppliers, supplier_id, "supplier")

    def get_buyer(self, buyer_id: str) -> BuyerProfile:
        return self._get(self.buyers, buyer_id, "buyer")

    def get_order(self, order_id: str) -> OrderRecord:
        return self._get(self.orders, order_id, "order")

    def get_logistics(self, shipment_id: str) -> LogisticsRecord:
        return self._get(self.logistics_by_shipment, shipment_id, "logistics shipment")

    def get_logistics_by_order(self, order_id: str) -> LogisticsRecord:
        return self._get(self.logistics_by_order, order_id, "logistics order")

    def get_acceptance_by_order(self, order_id: str) -> AcceptanceRecord:
        return self._get(self.acceptances_by_order, order_id, "acceptance")

    def get_receivable(self, receivable_id: str) -> ReceivableRecord:
        return self._get(self.receivables_by_id, receivable_id, "receivable")

    def get_receivable_by_order(self, order_id: str) -> ReceivableRecord:
        return self._get(self.receivables_by_order, order_id, "receivable order")

    def get_blacklist_entry(self, entity_id: str) -> BlacklistEntry:
        return self._get(self.blacklist_by_entity, entity_id, "blacklist entry")

    def get_application(self, application_id: str) -> SimulatorApplication:
        return self._get(self.applications, application_id, "application")

    def list_applications(self) -> List[SimulatorApplication]:
        return [item.model_copy(deep=True) for item in self.applications.values()]

    def list_blacklist_entries(self) -> List[BlacklistEntry]:
        return [item.model_copy(deep=True) for item in self.blacklist_by_entity.values()]

    def find_supplier(self, supplier_id: str) -> Optional[SupplierProfile]:
        return self._find(self.suppliers, supplier_id)

    def find_buyer(self, buyer_id: str) -> Optional[BuyerProfile]:
        return self._find(self.buyers, buyer_id)

    def find_order(self, order_id: str) -> Optional[OrderRecord]:
        return self._find(self.orders, order_id)

    def find_logistics(self, shipment_id: str) -> Optional[LogisticsRecord]:
        return self._find(self.logistics_by_shipment, shipment_id)

    def find_logistics_by_order(self, order_id: str) -> Optional[LogisticsRecord]:
        return self._find(self.logistics_by_order, order_id)

    def find_acceptance_by_order(self, order_id: str) -> Optional[AcceptanceRecord]:
        return self._find(self.acceptances_by_order, order_id)

    def find_receivable(self, receivable_id: str) -> Optional[ReceivableRecord]:
        return self._find(self.receivables_by_id, receivable_id)

    def find_receivable_by_order(self, order_id: str) -> Optional[ReceivableRecord]:
        return self._find(self.receivables_by_order, order_id)

    def find_blacklist_entry(self, entity_id: str) -> Optional[BlacklistEntry]:
        return self._find(self.blacklist_by_entity, entity_id)

    def find_application(self, application_id: str) -> Optional[SimulatorApplication]:
        return self._find(self.applications, application_id)

    def snapshot_for_application(self, application_id: str) -> Dict[str, Any]:
        """Return a deterministic, serializable bundle for a financing application."""

        application = self.get_application(application_id)
        snapshot: Dict[str, Any] = {
            "application": application.model_dump(mode="json"),
            "supplier": self.get_supplier(application.supplier_id).model_dump(mode="json"),
            "buyer": self.get_buyer(application.buyer_id).model_dump(mode="json"),
            "order": self.get_order(application.order_id).model_dump(mode="json"),
            "logistics": self.get_logistics(application.shipment_id).model_dump(mode="json"),
            "acceptance": self.get_acceptance_by_order(application.order_id).model_dump(mode="json"),
            "receivable": self.get_receivable(application.receivable_id).model_dump(mode="json"),
        }
        blacklist_hits: List[Dict[str, Any]] = []
        for entity_id in (application.supplier_id, application.buyer_id):
            entry = self.find_blacklist_entry(entity_id)
            if entry is not None:
                blacklist_hits.append(entry.model_dump(mode="json"))
        snapshot["blacklist_hits"] = blacklist_hits
        return snapshot

    @staticmethod
    def _find(mapping: Mapping[str, T], key: str) -> Optional[T]:
        item = mapping.get(key)
        return item.model_copy(deep=True) if item is not None else None

    @staticmethod
    def _get(mapping: Mapping[str, T], key: str, label: str) -> T:
        item = mapping.get(key)
        if item is None:
            raise SimulatorRecordNotFound(f"{label} not found: {key}")
        return item.model_copy(deep=True)


def build_simulator_bundle(seed_dir: Path | str | None = None) -> SimulatorBundle:
    """Load the local file-backed simulator bundle from seed assets."""

    root_dir = Path(seed_dir) if seed_dir is not None else SEED_DIR
    catalog = _load_catalog(root_dir)
    files = catalog.files

    suppliers = _index_records(
        _load_records(root_dir / files["suppliers"], SupplierProfile),
        lambda item: item.supplier_id,
        "supplier",
    )
    buyers = _index_records(
        _load_records(root_dir / files["buyers"], BuyerProfile),
        lambda item: item.buyer_id,
        "buyer",
    )
    orders = _index_records(
        _load_records(root_dir / files["orders"], OrderRecord),
        lambda item: item.order_id,
        "order",
    )
    logistics_records = _load_records(root_dir / files["logistics"], LogisticsRecord)
    logistics_by_shipment = _index_records(
        logistics_records,
        lambda item: item.shipment_id,
        "logistics shipment",
    )
    logistics_by_order = _index_records(
        logistics_records,
        lambda item: item.order_id,
        "logistics order",
    )
    acceptances_by_order = _index_records(
        _load_records(root_dir / files["acceptances"], AcceptanceRecord),
        lambda item: item.order_id,
        "acceptance",
    )
    receivables = _load_records(root_dir / files["receivables"], ReceivableRecord)
    receivables_by_id = _index_records(
        receivables,
        lambda item: item.receivable_id,
        "receivable",
    )
    receivables_by_order = _index_records(
        receivables,
        lambda item: item.order_id,
        "receivable order",
    )
    blacklist_by_entity = _index_records(
        _load_records(root_dir / files["blacklist"], BlacklistEntry),
        lambda item: item.entity_id,
        "blacklist entry",
    )
    applications = _index_records(
        _load_records(root_dir / files["applications"], SimulatorApplication),
        lambda item: item.application_id,
        "application",
    )

    return SimulatorBundle(
        root_dir=root_dir,
        catalog=catalog,
        suppliers=suppliers,
        buyers=buyers,
        orders=orders,
        logistics_by_shipment=logistics_by_shipment,
        logistics_by_order=logistics_by_order,
        acceptances_by_order=acceptances_by_order,
        receivables_by_id=receivables_by_id,
        receivables_by_order=receivables_by_order,
        blacklist_by_entity=blacklist_by_entity,
        applications=applications,
    )


def _load_catalog(seed_dir: Path) -> SeedCatalog:
    catalog_path = seed_dir / "catalog.json"
    if catalog_path.exists():
        payload = json.loads(catalog_path.read_text(encoding="utf-8"))
        return SeedCatalog.model_validate(payload)

    return SeedCatalog(
        files={
            "suppliers": "suppliers.json",
            "buyers": "buyers.json",
            "orders": "orders.json",
            "logistics": "logistics.json",
            "acceptances": "acceptances.json",
            "receivables": "receivables.json",
            "blacklist": "blacklist.json",
            "applications": "applications.jsonl",
        }
    )


def _load_records(path: Path, model: type[T]) -> List[T]:
    if not path.exists():
        raise FileNotFoundError(f"Seed file not found: {path}")

    if path.suffix.lower() == ".jsonl":
        records: List[T] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            records.append(model.model_validate(json.loads(stripped)))
        return records

    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return [model.model_validate(item) for item in payload]
    if isinstance(payload, dict) and isinstance(payload.get("records"), list):
        return [model.model_validate(item) for item in payload["records"]]
    return [model.model_validate(payload)]


def _index_records(records: Iterable[T], key_fn: Callable[[T], str], label: str) -> Dict[str, T]:
    indexed: Dict[str, T] = {}
    for record in records:
        key = key_fn(record)
        if key in indexed:
            raise ValueError(f"Duplicate {label} key detected: {key}")
        indexed[key] = record
    return indexed
