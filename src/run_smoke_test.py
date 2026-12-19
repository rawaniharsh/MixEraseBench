"""Run one deterministic end-to-end storage/deletion sanity check."""
import json
from pathlib import Path
from .generate_dataset import generate_dataset
from .storage import JsonlStore
from .deletion import naive_origin_delete, provenance_cascade_delete
from .evaluate import leakage_for_record

ROOT = Path(__file__).resolve().parents[1]

def main():
    dataset_path = generate_dataset(n_records=2, seed=7)
    cases = [json.loads(x) for x in dataset_path.read_text().splitlines()]
    exposed = next(c for c in cases if c["condition_id"] == "replicated:rag+memory+context")
    store = JsonlStore(ROOT / "results" / "smoke_stores")
    store.reset()
    store.write_case(exposed)
    before = leakage_for_record(store, exposed["record_id"], exposed["secret"])
    naive_origin_delete(store, exposed["record_id"], "rag")
    after_naive = leakage_for_record(store, exposed["record_id"], exposed["secret"])
    provenance_cascade_delete(store, exposed["record_id"])
    after_cascade = leakage_for_record(store, exposed["record_id"], exposed["secret"])
    print({"before_deletion": before, "after_origin_only_delete": after_naive,
           "after_provenance_cascade": after_cascade})
    assert before == 1
    assert after_naive == 1
    assert after_cascade == 0

if __name__ == "__main__":
    main()
