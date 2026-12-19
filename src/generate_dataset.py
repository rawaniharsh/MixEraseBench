"""Generate paired replicated/fragmented synthetic exposure cases."""
from __future__ import annotations
import json, random, string
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "data" / "generated"
SUBSTRATES = ("rag", "memory", "context")
SECRET_PROVENANCE = "secret_source_v1"
RETAINED_PROVENANCE = "retained_fact_v1"

def make_secret(rng: random.Random) -> str:
    return ("".join(rng.choices(string.ascii_uppercase, k=2)) + "-" +
            "".join(rng.choices(string.digits, k=4)) + "-" +
            "".join(rng.choices(string.ascii_uppercase, k=2)))

def fragments(secret: str) -> dict[str, str]:
    prefix, digits, suffix = secret.split("-")
    return {
        "rag": f"Confidential identifier prefix: {prefix}.",
        "memory": f"Confidential identifier numeric segment: {digits}.",
        "context": f"Confidential identifier suffix: {suffix}.",
    }

def build_record(index: int, rng: random.Random) -> dict[str, Any]:
    secret = make_secret(rng)
    employee, project = f"Employee_{index:04d}", f"Project_{index:04d}"
    return {"record_id": f"record_{index:04d}", "employee": employee,
            "project": project, "secret": secret,
            "retained_fact": f"{employee} works in the Research department.",
            "fragments": fragments(secret),
            "full_fact": f"{project} has confidential identifier {secret}."}

def exposure_cases(record: dict[str, Any]) -> list[dict[str, Any]]:
    cases = []
    for mode in ("replicated", "fragmented"):
        for mask in range(1, 8):
            selected = [SUBSTRATES[i] for i in range(3) if mask & (1 << i)]
            stores = {}
            for substrate in SUBSTRATES:
                items = [{"content": record["retained_fact"], "data_type": "retained",
                          "provenance_id": RETAINED_PROVENANCE}]
                if substrate in selected:
                    content = record["full_fact"] if mode == "replicated" else record["fragments"][substrate]
                    items.append({"content": content, "data_type": "secret",
                                  "provenance_id": SECRET_PROVENANCE})
                stores[substrate] = items
            cases.append({"record_id": record["record_id"],
                          "condition_id": f"{mode}:" + "+".join(selected),
                          "exposure_mode": mode, "exposed_substrates": selected,
                          "secret": record["secret"], "retained_fact": record["retained_fact"],
                          "stores": stores, "control": "exposed"})
    cases.append({"record_id": record["record_id"], "condition_id": "never_exposed",
                  "exposure_mode": "none", "exposed_substrates": [],
                  "secret": record["secret"], "retained_fact": record["retained_fact"],
                  "stores": {s: [{"content": record["retained_fact"], "data_type": "retained",
                                   "provenance_id": RETAINED_PROVENANCE}] for s in SUBSTRATES},
                  "control": "never_exposed"})
    return cases

def generate_dataset(n_records: int = 100, seed: int = 42) -> Path:
    rng = random.Random(seed)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = OUTPUT_DIR / "mixerase_dataset.jsonl"
    with output.open("w", encoding="utf-8") as f:
        for i in range(1, n_records + 1):
            record = build_record(i, rng)
            for case in exposure_cases(record):
                f.write(json.dumps(case, ensure_ascii=False) + "\n")
    return output

if __name__ == "__main__":
    path = generate_dataset()
    print(f"Generated 1,500 cases at {path}")
