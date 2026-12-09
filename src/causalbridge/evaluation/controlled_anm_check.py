"""Run the frozen ANM on a controlled suite, then compare with ``expected_anm``.

Selection and ANM settings come from the integrated 38-pair configuration, so
the threshold and row limits are not changed. Labels are read after every fit.
No model is called.
"""

import argparse
import json
from pathlib import Path

from causalbridge.discovery.anm_requests import ANMConfig, read_json
from causalbridge.discovery.contracts import SelectionSpec
from causalbridge.discovery.controlled import load_evaluator, load_runtime
from causalbridge.discovery.evidence import select_pair
from causalbridge.evaluation.integration import build_native_packages

FROZEN = Path("configs/final-track-b-integrated-38.json")


def frozen_settings(path: Path = FROZEN) -> tuple[SelectionSpec, ANMConfig]:
    config = read_json(path)
    return SelectionSpec(**config["selection"]), ANMConfig(**config["anm_config"])


def outcome(reference: str, released: str | None, status: str) -> str:
    if status != "ok":
        return "error"
    if released is None:
        return "abstain"
    if reference == "no_direction":
        return "released_without_reference"
    return "correct" if released == reference else "wrong"


def check_suite(root: Path, work: Path, config_path: Path = FROZEN) -> dict:
    spec, config = frozen_settings(config_path)
    manifest, pairs, ids = load_runtime(root)
    fits = {}
    for pair in pairs:
        selected = select_pair(pair, spec)
        packages = build_native_packages(selected, Path(work) / pair.case_id, config)
        if [p.evidence.package for p in packages] != ["E1", "E2", "E3", "E4"]:
            raise ValueError("Evidence packages did not build for " + pair.case_id)
        result = packages[3].evidence.method_result
        order = selected.selection.column_order
        released = None
        if result.predicted_direction is not None:
            cause = order[0] if result.predicted_direction == "A_to_B" else order[1]
            released = "first_to_second" if cause == 0 else "second_to_first"
        fits[pair.case_id] = dict(
            status=result.status,
            margin=result.margin,
            score_ab=result.score_ab,
            score_ba=result.score_ba,
            released=released,
            method_rows=len(selected.method_rows),
        )
    rows = []
    for label in load_evaluator(root, manifest, pairs, ids):
        fit = fits[label["case_id"]]
        result = outcome(label["reference_direction"], fit["released"], fit["status"])
        rows.append(
            dict(
                case_id=label["case_id"],
                suite_case=label["suite_case"],
                source_group=label["source_group"],
                reference_direction=label["reference_direction"],
                causal_direction=label["causal_direction"],
                released_direction=fit["released"],
                outcome=result,
                expected_anm=label["expected_anm"],
                flagged=result not in label["expected_anm"],
                margin=fit["margin"],
                score_ab=fit["score_ab"],
                score_ba=fit["score_ba"],
                method_rows=fit["method_rows"],
            )
        )
    counts = {}
    for row in rows:
        counts[row["outcome"]] = counts.get(row["outcome"], 0) + 1
    return dict(
        suite=manifest.suite,
        frozen_config=str(config_path),
        threshold=config.threshold,
        case_count=len(rows),
        outcome_counts=dict(sorted(counts.items())),
        flagged=[row["suite_case"] for row in rows if row["flagged"]],
        cases=sorted(rows, key=lambda row: row["suite_case"]),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.work.exists():
        raise FileExistsError("Use a fresh --work directory")
    report = check_suite(args.suite, args.work)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("suite", "outcome_counts", "flagged")}, indent=2))


if __name__ == "__main__":
    main()
