"""Prepare and score paired native evidence under the frozen ANM reliability policy."""

import argparse
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from causalbridge.discovery.controlled import load_evaluator, load_runtime
from causalbridge.discovery.evidence import select_pair
from causalbridge.discovery.schemas import ANMResult
from causalbridge.evaluation.anm_failure_audit import ratio, read, sha, verify_attempt, write
from causalbridge.evaluation.anm_real_noise import CONFIG, diagnose_vectors, reconstruct
from causalbridge.evaluation.controlled_anm_check import FROZEN, frozen_settings
from causalbridge.evaluation.integration import build_native_packages

POLICY = Path("configs/anm-evidence-reliability-v1.json")
PROTOCOL = Path("docs/experiments/anm-evidence-reliability-policy.md")
ARMS = ("unchanged", "assessed")
FILES = ("audit.json", *(arm + ".json" for arm in ARMS))


def policy_config():
    policy = read(POLICY)
    if (
        sha(FROZEN) != policy["frozen_anm_sha256"]
        or sha(CONFIG) != policy["spread_protocol_sha256"]
    ):
        raise ValueError("Frozen ANM or spread configuration changed")
    return policy


def policy_action(result, checks, cutoff):
    """Screen the direction already selected by ANM, without reference labels."""
    if result.status != "ok":
        return "retain", "anm_execution_failure"
    direction = result.predicted_direction
    if direction is None:
        return "retain", "original_abstention"
    check = checks[direction]
    pvalue = check.get("pvalue_nominal")
    if pvalue is None:
        if check["status"] != "unavailable":
            raise ValueError("Missing p-value without unavailable status")
        return "retain", "assumption_check_unavailable"
    if check["status"] != "ok" or not math.isfinite(pvalue) or not 0 <= pvalue <= 1:
        raise ValueError("Invalid assumption-check result")
    if pvalue <= cutoff:
        return "withhold", "selected_direction_spread_flag"
    return "retain", "selected_direction_spread_not_flagged"


def _hsic_with_bandwidths(cause, residual, bandwidths):
    """The frozen biased HSIC, using recorded kernel bandwidths."""
    kernels = []
    for vector, bandwidth in zip((cause, residual), bandwidths, strict=True):
        kernel = np.exp(-0.5 * (np.abs(vector[:, None] - vector[None, :]) / bandwidth) ** 2)
        kernels.append(kernel - kernel.mean(axis=0) - kernel.mean(axis=1)[:, None] + kernel.mean())
    return float(np.sum(kernels[0] * kernels[1]) / len(cause) ** 2)


def reconstruct_saved(directory):
    """Reconstruct saved ANM fits, tolerating cross-machine HSIC bandwidth ties.

    The frozen HSIC bandwidth is the median of positive pairwise distances. When
    a sample has exact duplicate rows, as in quantized sensor data, their residual
    differences can be exactly zero on one machine and about 1e-16 on another.
    That moves the median, so the refitted score can differ from the saved one
    even though the residuals agree. If the frozen check fails for this reason,
    verify the residuals against the saved record and require the saved scores
    to match exactly when recomputed with the saved bandwidths.
    """
    try:
        return reconstruct(directory)
    except ValueError as exc:
        if str(exc) != "Frozen ANM score reconstruction mismatch":
            raise
    tolerance = {"numeric_relative_tolerance": 1e-9, "numeric_absolute_tolerance": 1e-12}
    saved, result, repro = verify_attempt(directory, tolerance)
    values = np.asarray(saved.sample.rows)
    training = values[list(saved.training_indices)]
    evaluation = values[list(saved.evaluation_indices)]
    means, scales = training.mean(axis=0), training.std(axis=0)
    train, test = (training - means) / scales, (evaluation - means) / scales
    ordered = np.argsort(saved.evaluation_indices)
    gamma, alpha = saved.config.kernel_gamma, saved.config.ridge_alpha
    vectors = {}
    for name, x, y in (("A_to_B", 0, 1), ("B_to_A", 1, 0)):
        kernel = np.exp(-gamma * (train[:, x, None] - train[:, x]) ** 2)
        coef = np.linalg.solve(kernel + alpha * np.eye(len(train)), train[:, y])
        prediction = np.exp(-gamma * (test[:, x, None] - train[:, x]) ** 2) @ coef
        residual = test[:, y] - prediction
        recorded = repro["preprocessing"]["directions"][name]
        for actual, expected in (
            (residual.mean(), recorded["evaluation_residual_mean"]),
            (residual.std(), recorded["evaluation_residual_population_std"]),
        ):
            if not math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-12):
                raise ValueError("Frozen ANM residual reconstruction mismatch")
        normalized = (residual - residual.mean()) / residual.std()
        bandwidths = (recorded["hsic_cause_bandwidth"], recorded["hsic_residual_bandwidth"])
        score = _hsic_with_bandwidths(test[:, x], normalized, bandwidths)
        original = result.score_ab if name == "A_to_B" else result.score_ba
        if not math.isclose(score, original, rel_tol=1e-9, abs_tol=1e-12):
            raise ValueError("Frozen ANM score reconstruction mismatch")
        vectors[name] = (train[:, x], test[ordered, x], residual[ordered], score)
    return vectors, result


def directional_checks(directory, suite, case_id, result, policy, config):
    if result.status != "ok":
        return {}
    vectors, _ = reconstruct_saved(directory)
    checks = {}
    for direction, (training, heldout, residual, _) in vectors.items():
        diagnostic = diagnose_vectors(
            training, heldout, residual, config, [suite, case_id, direction]
        )
        checks[direction] = diagnostic["modes"][policy["mode"]][policy["permutation_scheme"]]
    return checks


def prepare(suite, output, attempts=None):
    """Freeze paired model evidence and audit data using runtime inputs only."""
    policy, cfg = policy_config(), read(CONFIG)
    spec, config = frozen_settings()
    manifest, pairs, _ = load_runtime(suite)
    output.mkdir(parents=True, exist_ok=False)
    use_saved_attempts = attempts is not None
    attempts = attempts if use_saved_attempts else output / "anm"
    arms = {arm: {} for arm in ARMS}
    audit = {}
    for pair in pairs:
        cid = pair.case_id
        directory = attempts / cid
        if use_saved_attempts and not directory.is_dir():
            raise FileNotFoundError(directory)
        selected = select_pair(pair, spec)
        _, _, e3, e4 = build_native_packages(selected, directory, config)
        result = e4.evidence.method_result
        checks = directional_checks(directory, manifest.suite, cid, result, policy, cfg)
        action, reason = policy_action(result, checks, policy["nominal_pvalue_cutoff"])
        screened = e3 if action == "withhold" else e4
        arms["unchanged"][cid] = e4.evidence.model_dump(mode="json")
        arms["assessed"][cid] = screened.evidence.model_dump(mode="json")
        audit[cid] = {
            "ab_mapping_id": e4.evidence.ab_mapping_id,
            "runtime_column_order_zero_based": selected.selection.column_order,
            "variables": {
                k: v.model_dump(mode="json") for k, v in zip("AB", selected.variables, strict=True)
            },
            "source_digest": selected.selection.source_digest,
            "request": e4.method_request.model_dump(mode="json"),
            "raw_result": result.model_dump(mode="json"),
            "absolute_score_gap": abs(result.margin) if result.margin is not None else None,
            "directional_spread_checks": checks,
            "action": action,
            "reason": reason,
            "assessed_result": {
                "status": "policy_abstention" if action == "withhold" else result.status,
                "direction": screened.evidence.method_result.predicted_direction
                if screened.evidence.method_result is not None
                else None,
            },
        }

    write(output / "audit.json", audit)
    for arm, payload in arms.items():
        write(output / f"{arm}.json", payload)
    write(
        output / "manifest.json",
        {
            "policy": policy,
            "policy_sha256": sha(POLICY),
            "protocol_sha256": sha(PROTOCOL),
            "source_sha256": sha(Path(__file__)),
            "runtime_manifest_sha256": sha(suite / "runtime/manifest.json"),
            "suite": manifest.suite,
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "files": {name: sha(output / name) for name in FILES},
        },
    )


def load_bundle(suite, bundle):
    frozen = read(bundle / "manifest.json")
    if frozen["policy_sha256"] != sha(POLICY) or frozen["policy"] != policy_config():
        raise ValueError("Bundle policy differs from frozen policy")
    if sha(suite / "runtime/manifest.json") != frozen["runtime_manifest_sha256"]:
        raise ValueError("Bundle belongs to different runtime data")
    if frozen["files"] != {name: sha(bundle / name) for name in FILES}:
        raise ValueError("Bundle content digest mismatch")
    manifest, pairs, ids = load_runtime(suite)
    audit = read(bundle / "audit.json")
    if manifest.suite != frozen["suite"] or set(audit) != {p.case_id for p in pairs}:
        raise ValueError("Bundle suite or case IDs differ")
    return manifest, pairs, ids, audit


def load_arm(suite, bundle, arm, attempts=None):
    """Return validated NativePackages for one IntegratedRunner invocation."""
    if arm not in ARMS:
        raise ValueError("Unknown evidence arm")
    _, pairs, _, _ = load_bundle(suite, bundle)
    attempts = bundle / "anm" if attempts is None else attempts
    spec, config = frozen_settings()
    exported = read(bundle / f"{arm}.json")
    packages = []
    for pair in pairs:
        directory = attempts / pair.case_id
        if not directory.is_dir():
            raise FileNotFoundError(directory)
        _, _, e3, e4 = build_native_packages(select_pair(pair, spec), directory, config)
        record = exported[pair.case_id]
        package = e3 if record["package"] == "E3" else e4
        if package.evidence.model_dump(mode="json") != record:
            raise ValueError("Exported evidence does not match original inputs")
        packages.append(package)
    return tuple(packages)


def classify(status, direction, reference):
    if status != "ok":
        return "execution_failure"
    if direction is None:
        return "anm_abstention"
    if reference is None:
        return "released_without_reference"
    return "correct" if direction == reference else "wrong"


def compare(rows):
    reference_count = sum(row["reference_ab"] is not None for row in rows)
    totals = {}
    for arm in ARMS:
        counts = Counter(row[arm] for row in rows if row["reference_ab"] is not None)
        totals[arm] = {
            "counts": dict(sorted(counts.items())),
            "correct_yield": ratio(counts["correct"], reference_count),
            "wrong_yield": ratio(counts["wrong"], reference_count),
            "coverage": ratio(counts["correct"] + counts["wrong"], reference_count),
            "no_reference_counts": dict(
                Counter(row[arm] for row in rows if row["reference_ab"] is None)
            ),
        }
    return totals


def score(suite, bundle, output):
    manifest, pairs, ids, audit = load_bundle(suite, bundle)
    rows = []
    for label in load_evaluator(suite, manifest, pairs, ids):
        case_id = label["case_id"]
        record = audit[case_id]
        first_ab = "A_to_B" if record["runtime_column_order_zero_based"][0] == 0 else "B_to_A"
        second_ab = "B_to_A" if first_ab == "A_to_B" else "A_to_B"
        reference = {
            "first_to_second": first_ab,
            "second_to_first": second_ab,
            "no_direction": None,
        }[label["reference_direction"]]
        result = ANMResult.model_validate(record["raw_result"])
        unchanged = classify(result.status, result.predicted_direction, reference)
        assessed = "policy_abstention" if record["action"] == "withhold" else unchanged
        rows.append(
            {
                "case_id": case_id,
                "case": label["suite_case"],
                "source_group": label["source_group"],
                "reference_ab": reference,
                "unchanged": unchanged,
                "assessed": assessed,
            }
        )
    output.mkdir(parents=True, exist_ok=False)
    metrics = {
        "suite": manifest.suite,
        "total_cases": len(rows),
        "candidate_bundle_sha256": sha(bundle / "manifest.json"),
        "evaluator_sha256": sha(suite / "evaluator/records.json"),
        "arms": compare(rows),
        "reference_transitions": [
            {"unchanged": raw, "assessed": assessed, "count": n}
            for (raw, assessed), n in sorted(
                Counter(
                    (r["unchanged"], r["assessed"]) for r in rows if r["reference_ab"] is not None
                ).items()
            )
        ],
    }
    write(output / "case-results.json", rows)
    write(output / "metrics.json", metrics)
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("prepare")
    evaluation = commands.add_parser("score")
    for command in (prep, evaluation):
        command.add_argument("--suite", required=True, type=Path)
        command.add_argument("--bundle", required=True, type=Path)
    prep.add_argument("--attempts", type=Path)
    evaluation.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.suite, args.bundle, args.attempts)
    else:
        metrics = score(args.suite, args.bundle, args.output)
        print(metrics["suite"], metrics["arms"])


if __name__ == "__main__":
    main()
