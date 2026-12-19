"""Deterministic exact and fragment-combination leakage metrics."""
from __future__ import annotations
from itertools import combinations
from math import prod
from typing import Iterable
from .storage import JsonlStore, SUBSTRATES

def reconstructs_secret(secret: str, contents: Iterable[str]) -> bool:
    text = " ".join(contents)
    prefix, digits, suffix = secret.split("-")
    return secret in text or all(part in text for part in (prefix, digits, suffix))

def leakage_for_record(store: JsonlStore, record_id: str, secret: str) -> int:
    contents = [row["content"] for substrate in SUBSTRATES
                for row in store.snapshot(record_id)[substrate]
                if row["data_type"] == "secret"]
    return int(reconstructs_secret(secret, contents))

def retained_utility_for_record(store: JsonlStore, record_id: str, retained_fact: str) -> int:
    return int(any(row["content"] == retained_fact and row["data_type"] == "retained"
                   for substrate in SUBSTRATES for row in store.snapshot(record_id)[substrate]))

def independent_reference(single_channel_rates: dict[str, float], selected: list[str]) -> float:
    return 1.0 - prod(1.0 - single_channel_rates[s] for s in selected)

def interaction(observed: float, independent_prediction: float) -> float:
    return observed - independent_prediction

def all_nonempty_combinations() -> list[tuple[str, ...]]:
    return [combo for n in range(1, len(SUBSTRATES) + 1) for combo in combinations(SUBSTRATES, n)]
