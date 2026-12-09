"""Offline frozen ANM replay, Sachs spread diagnostics, and historical risk curves."""

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from causalbridge.discovery.anm import load_anm_artifacts
from causalbridge.discovery.controlled import load_evaluator, load_runtime
from causalbridge.discovery.evidence import select_pair
from causalbridge.discovery.schemas import canonical_digest
from causalbridge.evaluation.anm_failure_audit import ratio, read, sha, write
from causalbridge.evaluation.anm_real_noise import CONFIG, diagnose_vectors, holm, reconstruct
from causalbridge.evaluation.controlled_anm_check import FROZEN, frozen_settings, outcome
from causalbridge.evaluation.integration import build_native_packages

SACHS = Path("data/sachs-cd3cd28-v1")
CHAMBERS = Path("data/causal-chambers-lt-v1")
AUDIT = Path("artifacts/anm-decision-audit-20261121")
BASELINES = Path("artifacts/controlled-anm-check-v1")
CHECKS = {
    "primary": ("mean_detrended", "iid"),
    "raw_iid": ("raw", "iid"),
    "detrended_blocks": ("mean_detrended", "saved_order_blocks"),
}


def risk_curve(rows):
    """Group equal margins and only retain original directional outputs."""
    by_margin = {}
    for row in rows:
        kind = row["original_outcome"]
        direction = row["original_direction"]
        if direction is None:
            if kind not in {"abstention", "execution_failure"}:
                raise ValueError("Missing original direction")
            continue
        if kind != ("correct" if direction == row["reference"] else "wrong"):
            raise ValueError("Historical label mismatch")
        a, b = (row["directions"][d]["original_hsic"] for d in ("A_to_B", "B_to_A"))
        by_margin.setdefault(abs(b - a), Counter())[kind] += 1

    def point(cutoff, correct, wrong):
        return {
            "minimum_absolute_gap": cutoff,
            "retained": correct + wrong,
            "correct": correct,
            "wrong": wrong,
            "coverage": ratio(correct + wrong, len(rows)),
            "risk": ratio(wrong, correct + wrong),
            "correct_yield": ratio(correct, len(rows)),
            "wrong_yield": ratio(wrong, len(rows)),
        }

    points = [point(None, 0, 0)]
    totals = Counter()
    for gap in sorted(by_margin, reverse=True):
        totals.update(by_margin[gap])
        points.append(point(gap, totals["correct"], totals["wrong"]))
    return points


def historical_curves():
    rows = read(AUDIT / "records.json")
    if canonical_digest(rows) != read(AUDIT / "completion.json")["records_digest"]:
        raise ValueError("Historical decision digest mismatch")
    if Counter(r["panel"] for r in rows) != {"pilot17": 17, "validation38": 38}:
        raise ValueError("Unexpected historical panel sizes")
    if len({(r["panel"], r["pair_id"]) for r in rows}) != 55:
        raise ValueError("Repeated historical pair")
    return {
        panel: risk_curve([r for r in rows if r["panel"] == panel])
        for panel in ("pilot17", "validation38")
    }


def suite_diagnostics(output, cfg, suite, baseline_path):
    selection, config = frozen_settings()
    manifest, pairs, ids = load_runtime(suite)
    if len(pairs) != 14:
        raise ValueError("Expected 14 pairs")
    computed = {}
    for pair in pairs:
        selected = select_pair(pair, selection)
        directory = output / "anm" / pair.case_id
        build_native_packages(selected, directory, config)
        artifacts = load_anm_artifacts(directory)
        result = artifacts.result
        directions = {}
        if result.status == "ok":
            vectors, _ = reconstruct(directory)
            for direction, (xt, x, residual, score) in vectors.items():
                directions[direction] = {
                    "reconstructed_hsic": score,
                    **diagnose_vectors(xt, x, residual, cfg, [suite.name, pair.case_id, direction]),
                }
        computed[pair.case_id] = (selected.selection.column_order, artifacts, directions)

    baseline = {r["suite_case"]: r for r in read(baseline_path)["cases"]}
    rows = []
    for label in load_evaluator(suite, manifest, pairs, ids):
        cid = label["case_id"]
        order, artifacts, directions = computed[cid]
        result = artifacts.result
        reference = label["reference_direction"]
        reference_ab = None
        if reference in ("first_to_second", "second_to_first"):
            reference_ab = "A_to_B" if order[0] == (reference == "second_to_first") else "B_to_A"
        elif reference != "no_direction":
            raise ValueError("Invalid reference direction")
        released = None
        if result.predicted_direction is not None:
            cause = order[0] if result.predicted_direction == "A_to_B" else order[1]
            released = "first_to_second" if cause == 0 else "second_to_first"
        saved_baseline = baseline[label["suite_case"]]
        rows.append(
            {
                "case_id": cid,
                "pair": label["suite_case"],
                "link_type": label["details"].get("influence"),
                "reference_ab": reference_ab,
                "decision": result.decision,
                "outcome": outcome(reference, released, result.status),
                "baseline_decision_matches": released == saved_baseline["released_direction"],
                "request_digest": canonical_digest(artifacts.request.model_dump(mode="json")),
                "result_digest": canonical_digest(result.model_dump(mode="json")),
                "directions": directions,
                "reference_checks": {},
            }
        )

    counts = {}
    reference_rows = [row for row in rows if row["reference_ab"] is not None]
    for name, (mode, scheme) in CHECKS.items():
        checks = [
            r["directions"]
            .get(r["reference_ab"], {})
            .get("modes", {})
            .get(mode, {})
            .get(scheme, {"status": "unavailable", "reason": "anm_error"})
            for r in reference_rows
        ]
        adjusted = holm([c.get("pvalue_nominal") for c in checks])
        counts[name] = {}
        for row, check, p in zip(reference_rows, checks, adjusted, strict=True):
            flag = p <= cfg["alpha"] if p is not None else None
            row["reference_checks"][name] = {**check, "holm_pvalue_nominal": p, "flagged": flag}
            bucket = counts[name].setdefault(
                row["outcome"], {"flagged": 0, "testable": 0, "unavailable": 0}
            )
            bucket["flagged"] += flag is True
            bucket["testable"] += flag is not None
            bucket["unavailable"] += flag is None
    return rows, counts


def run(output, suite=SACHS):
    baseline_path = BASELINES / (suite.name + ".json")
    output.mkdir(parents=True, exist_ok=False)
    sources = [
        FROZEN,
        CONFIG,
        baseline_path,
        AUDIT / "records.json",
        AUDIT / "completion.json",
        suite / "runtime/manifest.json",
        suite / "evaluator/records.json",
        Path("docs/experiments/sachs-anm-reliability.md"),
        Path(__file__),
    ]
    cfg = read(CONFIG)
    write(
        output / "manifest.json",
        {
            "input_sha256": {
                str(p.relative_to(Path.cwd()) if p.is_absolute() else p): sha(p) for p in sources
            },
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "spread_config": cfg,
            "case_count": 14,
        },
    )
    rows, counts = suite_diagnostics(output, cfg, suite, baseline_path)
    curves = historical_curves()
    summary = {
        "suite": suite.name,
        "reference_outcomes": dict(Counter(r["outcome"] for r in rows if r["reference_ab"])),
        "no_reference_outcomes": dict(Counter(r["outcome"] for r in rows if not r["reference_ab"])),
        "baseline_direction_disagreements": [
            r["pair"] for r in rows if not r["baseline_decision_matches"]
        ],
        "spread_flags": counts,
        "historical_curves": curves,
    }
    write(output / "case-diagnostics.json", rows)
    write(output / "metrics.json", summary)
    fields = [
        "panel",
        "minimum_absolute_gap",
        "retained",
        "correct",
        "wrong",
        "coverage",
        "risk",
        "correct_yield",
        "wrong_yield",
    ]
    with (output / "risk-coverage.csv").open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for panel, points in curves.items():
            for point in points:
                writer.writerow(
                    {
                        "panel": panel,
                        **{
                            key: value["rate"] if isinstance(value, dict) else value
                            for key, value in point.items()
                        },
                    }
                )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--suite", choices=("sachs", "chambers"), default="sachs")
    args = parser.parse_args()
    summary = run(args.output, SACHS if args.suite == "sachs" else CHAMBERS)
    print(summary["suite"], summary["reference_outcomes"], summary["no_reference_outcomes"])
    print("Baseline direction disagreements:", summary["baseline_direction_disagreements"])
    print("Primary spread checks:", summary["spread_flags"]["primary"])


if __name__ == "__main__":
    main()
