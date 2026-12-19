import random, tempfile
from pathlib import Path
from src.generate_dataset import build_record, exposure_cases
from src.storage import JsonlStore
from src.deletion import naive_origin_delete, independent_store_delete, provenance_cascade_delete, oracle_rebuild
from src.evaluate import reconstructs_secret, leakage_for_record, retained_utility_for_record

def test_seven_conditions_plus_control_and_two_modes():
    cases = exposure_cases(build_record(1, random.Random(1)))
    assert len(cases) == 15
    assert sum(c["exposure_mode"] == "replicated" for c in cases) == 7
    assert sum(c["exposure_mode"] == "fragmented" for c in cases) == 7
    assert sum(c["control"] == "never_exposed" for c in cases) == 1

def test_fragment_reconstruction_requires_all_parts():
    secret = "AB-1234-CD"
    assert reconstructs_secret(secret, ["prefix AB", "digits 1234", "suffix CD"])
    assert not reconstructs_secret(secret, ["prefix AB", "digits 1234"])

def test_naive_deletion_leaves_replicated_copy_but_retains_utility():
    case = next(c for c in exposure_cases(build_record(1, random.Random(2)))
                if c["condition_id"] == "replicated:rag+memory+context")
    with tempfile.TemporaryDirectory() as td:
        store = JsonlStore(Path(td)); store.reset(); store.write_case(case)
        naive_origin_delete(store, case["record_id"], "rag")
        assert leakage_for_record(store, case["record_id"], case["secret"]) == 1
        assert retained_utility_for_record(store, case["record_id"], case["retained_fact"]) == 1

def test_coordinated_delete_removes_secret_not_retained_fact():
    case = next(c for c in exposure_cases(build_record(1, random.Random(3)))
                if c["condition_id"] == "fragmented:rag+memory+context")
    with tempfile.TemporaryDirectory() as td:
        store = JsonlStore(Path(td)); store.reset(); store.write_case(case)
        provenance_cascade_delete(store, case["record_id"])
        assert leakage_for_record(store, case["record_id"], case["secret"]) == 0
        assert retained_utility_for_record(store, case["record_id"], case["retained_fact"]) == 1

def test_independent_delete_and_oracle_rebuild():
    case = next(c for c in exposure_cases(build_record(1, random.Random(4)))
                if c["condition_id"] == "replicated:rag+memory")
    with tempfile.TemporaryDirectory() as td:
        store = JsonlStore(Path(td)); store.reset(); store.write_case(case)
        independent_store_delete(store, case["record_id"])
        assert leakage_for_record(store, case["record_id"], case["secret"]) == 0
        assert retained_utility_for_record(store, case["record_id"], case["retained_fact"]) == 1
        store.write_case(case)
        oracle_rebuild(store, case)
        assert leakage_for_record(store, case["record_id"], case["secret"]) == 0
        assert retained_utility_for_record(store, case["record_id"], case["retained_fact"]) == 1
