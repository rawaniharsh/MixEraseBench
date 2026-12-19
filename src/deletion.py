"""Deletion baselines operating on secret provenance, not retained facts."""
from __future__ import annotations
from .storage import JsonlStore, SUBSTRATES
from .generate_dataset import SECRET_PROVENANCE

def naive_origin_delete(store: JsonlStore, record_id: str, origin: str) -> None:
    store.delete_provenance(record_id, SECRET_PROVENANCE, [origin])

def independent_store_delete(store: JsonlStore, record_id: str) -> None:
    for substrate in SUBSTRATES:
        store.delete_provenance(record_id, SECRET_PROVENANCE, [substrate])

def provenance_cascade_delete(store: JsonlStore, record_id: str) -> None:
    store.delete_provenance(record_id, SECRET_PROVENANCE)

def oracle_rebuild(store: JsonlStore, authorized_case: dict) -> None:
    """Rebuild from authorized retained facts only; secret source is excluded."""
    store.reset()
    retained_only = {**authorized_case, "stores": {
        s: [r for r in rows if r["data_type"] == "retained"]
        for s, rows in authorized_case["stores"].items()
    }}
    store.write_case(retained_only)
