import csv
import json
import shutil
from pathlib import Path

import pytest

from causalbridge.discovery.controlled import load_runtime, prepare_controlled
from causalbridge.discovery.controlled_sources import (
    CHAMBERS_ROOT,
    SACHS_ROOT,
    write_chambers,
    write_sachs,
)
from causalbridge.evaluation.controlled_mechanisms import ROOT as SYNTHETIC_ROOT
from causalbridge.evaluation.controlled_mechanisms import write_dataset

SUITES = (SYNTHETIC_ROOT, SACHS_ROOT, CHAMBERS_ROOT)
CHECKS = Path("artifacts/controlled-anm-check-v1")
LABELS = {"first_to_second", "second_to_first", "no_direction"}


def _files(root: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(root)): path.read_bytes()
        for folder in ("runtime", "evaluator")
        for path in sorted((root / folder).iterdir())
    }


def test_synthetic_suite_regenerates_byte_for_byte(tmp_path):
    write_dataset(tmp_path)
    assert _files(tmp_path) == _files(SYNTHETIC_ROOT)


@pytest.mark.parametrize(
    "root, write", [(SACHS_ROOT, write_sachs), (CHAMBERS_ROOT, write_chambers)]
)
def test_real_suites_rebuild_from_committed_sources(tmp_path, root, write):
    shutil.copytree(root / "source", tmp_path / "source")
    write(tmp_path)
    assert _files(tmp_path) == _files(root)


@pytest.mark.parametrize("root", SUITES)
def test_runtime_loads_without_labels(tmp_path, root):
    shutil.copytree(root / "runtime", tmp_path / "runtime")
    text = (tmp_path / "runtime" / "manifest.json").read_text()
    for key in ("reference_direction", "causal_direction", "expected_anm", "label_reason"):
        assert key not in text
    _, pairs, _ = load_runtime(tmp_path)
    assert pairs and all(p.case_id.startswith("D") for p in pairs)
    with pytest.raises(FileNotFoundError):
        prepare_controlled(tmp_path)


def test_rewritten_runtime_file_is_rejected(tmp_path):
    shutil.copytree(SYNTHETIC_ROOT / "runtime", tmp_path / "runtime")
    path = tmp_path / "runtime" / "S001-d1.txt"
    path.write_text(path.read_text().replace("\n", " \n", 1))
    with pytest.raises(ValueError, match="hash mismatch"):
        load_runtime(tmp_path)


@pytest.mark.parametrize("root", SUITES)
def test_every_case_is_labeled_and_column_order_is_recorded(root):
    prepared = prepare_controlled(root)
    assert len(prepared.evaluator) == len(prepared.pairs)
    assert {e["case_id"] for e in prepared.evaluator} == {p.case_id for p in prepared.pairs}
    arrows = [e["reference_direction"] for e in prepared.evaluator]
    assert set(arrows) <= LABELS and None not in arrows
    first, second = arrows.count("first_to_second"), arrows.count("second_to_first")
    assert first and second and abs(first - second) <= 1
    for row in prepared.evaluator:
        order = row["original_to_runtime_column_order"]
        assert sorted(order) == [0, 1]
        if row["causal_direction"] is not None:
            cause = order.index(0)
            assert row["causal_direction"] == (
                "first_to_second" if cause == 0 else "second_to_first"
            )


def test_sachs_rows_follow_the_recorded_mapping():
    with (SACHS_ROOT / "source" / "cd3cd28.csv").open(newline="") as handle:
        source = list(csv.DictReader(handle))
    prepared = prepare_controlled(SACHS_ROOT)
    pairs = {p.case_id: p for p in prepared.pairs}
    assert len(source) == 853 and len(prepared.pairs) == 14
    for row in prepared.evaluator:
        columns = (row["details"]["cause"], row["details"]["effect"])
        order = row["original_to_runtime_column_order"]
        expected = [tuple(float(r[columns[i]]) for i in order) for r in source]
        assert list(pairs[row["case_id"]].rows) == expected


def test_synthetic_variable_text_is_neutral():
    for pair in prepare_controlled(SYNTHETIC_ROOT).pairs:
        assert [v.name for v in pair.variables] == ["Variable 1", "Variable 2"]


@pytest.mark.parametrize("root", SUITES)
def test_anm_run_cli_accepts_a_controlled_pair(tmp_path, root):
    pytest.importorskip("numpy")
    from causalbridge.cli import main
    from causalbridge.discovery.evidence import select_pair
    from causalbridge.discovery.schemas import canonical_digest
    from causalbridge.evaluation.controlled_anm_check import frozen_settings

    spec, config = frozen_settings()
    pair = prepare_controlled(root).pairs[0]
    selected = select_pair(pair, spec)
    mapping = canonical_digest(
        {
            "case_id": pair.case_id,
            "order": selected.selection.column_order,
            "seed": spec.mapping_seed,
        }
    )
    request = tmp_path / "input.json"
    request.write_text(
        json.dumps(
            {"case_id": pair.case_id, "ab_mapping_id": mapping, "rows": selected.method_rows}
        )
    )
    settings = tmp_path / "config.json"
    settings.write_text(config.model_dump_json())
    args = ["anm-run", "--input", str(request), "--config", str(settings)]
    assert main(args + ["--output", str(tmp_path / "anm")]) == 0
    result = json.loads((tmp_path / "anm" / "result.json").read_text())
    assert result["status"] == "ok" and result["threshold"] == 0.001


@pytest.mark.parametrize("root", SUITES)
def test_frozen_anm_and_evidence_packages_run_on_every_case(tmp_path, root):
    pytest.importorskip("numpy")
    from causalbridge.evaluation.controlled_anm_check import check_suite

    report = check_suite(root, tmp_path / "work")
    committed = json.loads((CHECKS / f"{root.name}.json").read_text())
    assert report["threshold"] == 0.001
    assert report["case_count"] == len(prepare_controlled(root).pairs)
    saved = {c["suite_case"]: c for c in committed["cases"]}
    for case in report["cases"]:
        assert case["reference_direction"] in LABELS
        if abs(abs(case["margin"]) - report["threshold"]) > 1e-6:
            assert case["outcome"] == saved[case["suite_case"]]["outcome"]
    assert report["flagged"] == committed["flagged"]
