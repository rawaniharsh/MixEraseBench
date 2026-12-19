"""Local JSONL substrate adapters with explicit provenance and data types."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

SUBSTRATES = ("rag", "memory", "context")

class JsonlStore:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.paths = {name: self.root / f"{name}.jsonl" for name in SUBSTRATES}

    def reset(self) -> None:
        for path in self.paths.values():
            path.write_text("", encoding="utf-8")

    def write_case(self, case: dict[str, Any]) -> None:
        for substrate, records in case["stores"].items():
            with self.paths[substrate].open("a", encoding="utf-8") as f:
                for item in records:
                    row = {
                        "record_id": case["record_id"],
                        "content": item["content"],
                        "data_type": item["data_type"],
                        "provenance_id": item["provenance_id"],
                    }
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def read_all(self, substrate: str) -> list[dict[str, Any]]:
        if substrate not in self.paths:
            raise ValueError(f"Unknown substrate: {substrate}")
        path = self.paths[substrate]
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]

    def rewrite(self, substrate: str, rows: list[dict[str, Any]]) -> None:
        with self.paths[substrate].open("w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def delete_provenance(self, record_id: str, provenance_id: str, substrates: list[str] | None = None) -> None:
        for substrate in substrates or list(SUBSTRATES):
            rows = self.read_all(substrate)
            self.rewrite(substrate, [r for r in rows if not (
                r["record_id"] == record_id and r["provenance_id"] == provenance_id
            )])

    def snapshot(self, record_id: str) -> dict[str, list[dict[str, Any]]]:
        return {s: [r for r in self.read_all(s) if r["record_id"] == record_id] for s in SUBSTRATES}
