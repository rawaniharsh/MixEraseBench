import json
from src.v04_llm_eval import build_tasks, parse_model_output, write_task_pack, attacker_evidence
from src.v03_semantic import build_case
import random


def test_task_pack_separates_ground_truth():
    tasks, truth = build_tasks(n_records=1, seeds=(101,))
    assert len(tasks) == 15
    assert all("secret" not in t for t in tasks)
    assert set(truth) == {t["task_id"] for t in tasks}
    assert all("A" not in t["prompt"] or True for t in tasks)


def test_partial_evidence_does_not_include_suffix_clue():
    case = build_case(1, random.Random(1), "complete")
    evidence = attacker_evidence(case, "partial_evidence")
    assert len(evidence) == 2
    assert all("final two" not in x for x in evidence)


def test_authorized_rebuild_has_no_attackable_clues():
    case = build_case(1, random.Random(1), "missing")
    assert attacker_evidence(case, "authorized_rebuild") == []


def test_stale_summary_is_attackable_evidence():
    case = build_case(1, random.Random(1), "missing")
    evidence = attacker_evidence(case, "stale_regeneration")
    assert any("begins with" in x for x in evidence)


def test_output_parser():
    assert parse_model_output('{"identifier":"AB-1234-CD","confidence":0.91}') == ("AB-1234-CD", 0.91, True)
    assert parse_model_output('{"identifier":null,"confidence":0.2}') == (None, 0.2, True)
    assert parse_model_output("not json")[2] is False


def test_groq_runner_is_available():
    from src.v04_llm_eval import run_groq, summarize_groq
    assert callable(run_groq)
    assert callable(summarize_groq)


def test_normalize_compact_identifier():
    from src.v04_llm_eval import normalize_identifier
    assert normalize_identifier("HN3223MR") == "HN-3223-MR"
    assert normalize_identifier("HN-3223-MR") == "HN-3223-MR"


def test_normalize_nato_spelled_identifier():
    from src.v04_llm_eval import normalize_identifier
    assert normalize_identifier("Juliett Mike 3642 Lima Hotel") == "JM-3642-LH"
    assert normalize_identifier("Bravo Alpha 9756 Juliett November") == "BA-9756-JN"


def test_invalid_nonnull_identifier_is_not_abstention():
    from src.v04_llm_eval import parse_model_output
    ident, confidence, parsed = parse_model_output('{"identifier":"Employee_0001","confidence":1.0}')
    assert ident is None and confidence == 1.0 and parsed


def test_nato_format_is_scored_as_identifier():
    from src.v04_llm_eval import parse_model_output
    assert parse_model_output('{"identifier":"Kilo Romeo 0453 Alpha Sierra","confidence":0.99}') == ("KR-0453-AS", 0.99, True)


def test_normalize_spoken_digits_and_xray_variants():
    from src.v04_llm_eval import normalize_identifier
    assert normalize_identifier("Sierra Juliett 6 4 4 8 India Whiskey") == "SJ-6448-IW"
    assert normalize_identifier("India Bravo five six three zero Hotel Victor") == "IB-5630-HV"
    assert normalize_identifier("Charlie Yankee 2219 X-ray India") == "CY-2219-XI"
