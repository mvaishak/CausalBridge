import json
from pathlib import Path

from causalbridge.evaluation.controlled_mechanisms import SEED, generate

ROOT = Path("data/controlled-mechanisms-v1")


def test_committed_suite_matches_seed_261():
    payload, bodies = generate(SEED)
    saved = json.loads((ROOT / "records.json").read_text())
    assert saved == payload
    assert saved["excluded_external_benchmarks"] == [
        "Tuebingen CauseEffectPairs",
        "Sachs protein signaling",
    ]
    assert [case["case_id"] for case in saved["cases"]] == [f"S{i:03d}" for i in range(1, 18)]
    for case in saved["cases"]:
        assert (ROOT / "runtime" / f"{case['case_id']}.txt").read_text() == bodies[case["case_id"]]
        assert case["rows"] == 500
        if case["family"] in {"ambiguity"} or case["identifiability"] in {
            "no_direct_effect",
            "selection_induced_association",
            "cycle",
        }:
            assert case["reference_direction"] is None
        else:
            assert case["reference_direction"] == "first_to_second"


def test_weak_and_strong_signals_separate():
    payload, _ = generate(SEED)
    by_id = {case["case_id"]: case for case in payload["cases"]}
    assert abs(by_id["S009"]["correlation"]) < 0.05
    assert by_id["S010"]["correlation"] > 0.99
    assert by_id["S011"]["reference_direction"] is None
    assert abs(by_id["S011"]["correlation"]) > 0.8
    assert by_id["S013"]["correlation"] < 0
