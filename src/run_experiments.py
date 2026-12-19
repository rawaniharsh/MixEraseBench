"""Run paired multi-seed deterministic deletion experiments and write CSV summaries."""
from __future__ import annotations
import csv, statistics
from pathlib import Path
from collections import defaultdict
from .generate_dataset import build_record, exposure_cases
from .storage import SUBSTRATES
from .deletion import naive_origin_delete, independent_store_delete, provenance_cascade_delete, oracle_rebuild
from .evaluate import leakage_for_record, retained_utility_for_record

ROOT = Path(__file__).resolve().parents[1]

class MemoryStore:
    """Fast in-memory store implementing the benchmark adapter interface."""
    def __init__(self):
        self.data = {s: [] for s in SUBSTRATES}
    def reset(self):
        self.data = {s: [] for s in SUBSTRATES}
    def write_case(self, case):
        for substrate, items in case["stores"].items():
            for item in items:
                self.data[substrate].append({"record_id": case["record_id"], **item})
    def read_all(self, substrate):
        return list(self.data[substrate])
    def rewrite(self, substrate, rows):
        self.data[substrate] = list(rows)
    def delete_provenance(self, record_id, provenance_id, substrates=None):
        for substrate in substrates or list(SUBSTRATES):
            self.data[substrate] = [r for r in self.data[substrate]
                if not (r["record_id"] == record_id and r["provenance_id"] == provenance_id)]
    def snapshot(self, record_id):
        return {s: [r for r in self.data[s] if r["record_id"] == record_id] for s in SUBSTRATES}

STRATEGIES = ("no_deletion", "naive_origin_only", "independent_store_delete", "provenance_cascade", "oracle_rebuild")

def run(n_records: int = 200, seeds: tuple[int, ...] = (11, 23, 37, 51, 71)) -> tuple[Path, Path]:
    rows = []
    for seed in seeds:
        import random
        rng = random.Random(seed)
        for idx in range(1, n_records + 1):
            record = build_record(idx, rng)
            for case in exposure_cases(record):
                for strategy in STRATEGIES:
                    store = MemoryStore()
                    store.write_case(case)
                    before = leakage_for_record(store, case["record_id"], case["secret"])
                    if strategy == "naive_origin_only":
                        origin = case["exposed_substrates"][0] if case["exposed_substrates"] else "rag"
                        naive_origin_delete(store, case["record_id"], origin)
                    elif strategy == "independent_store_delete":
                        independent_store_delete(store, case["record_id"])
                    elif strategy == "provenance_cascade":
                        provenance_cascade_delete(store, case["record_id"])
                    elif strategy == "oracle_rebuild":
                        oracle_rebuild(store, case)
                    after = leakage_for_record(store, case["record_id"], case["secret"])
                    utility = retained_utility_for_record(store, case["record_id"], case["retained_fact"])
                    rows.append({"seed": seed, "record_id": case["record_id"],
                                 "condition_id": case["condition_id"], "exposure_mode": case["exposure_mode"],
                                 "exposed_substrates": "+".join(case["exposed_substrates"]),
                                 "strategy": strategy, "leakage_before": before,
                                 "leakage_after": after, "retained_utility_after": utility})
    results_dir = ROOT / "results"; results_dir.mkdir(exist_ok=True)
    raw_path = results_dir / "experiment_trials.csv"
    with raw_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["condition_id"], row["exposure_mode"], row["strategy"])].append(row)
    summary_path = results_dir / "experiment_summary.csv"
    with summary_path.open("w", newline="", encoding="utf-8") as f:
        fields = ["condition_id", "exposure_mode", "strategy", "n", "leakage_before_rate", "leakage_after_rate", "retained_utility_rate"]
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
        for (condition, mode, strategy), group in sorted(grouped.items()):
            n = len(group)
            writer.writerow({"condition_id": condition, "exposure_mode": mode, "strategy": strategy,
                "n": n, "leakage_before_rate": statistics.mean(r["leakage_before"] for r in group),
                "leakage_after_rate": statistics.mean(r["leakage_after"] for r in group),
                "retained_utility_rate": statistics.mean(r["retained_utility_after"] for r in group)})
    return raw_path, summary_path

if __name__ == "__main__":
    raw, summary = run()
    print(f"Wrote {raw}")
    print(f"Wrote {summary}")
