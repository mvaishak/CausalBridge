"""Approved ten-case integration pilot; no full-roster execution entry point."""

import argparse
import hashlib
import json
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from causalbridge.discovery.anm import load_anm_artifacts
from causalbridge.discovery.controlled import load_evaluator, load_runtime
from causalbridge.discovery.evidence import select_pair
from causalbridge.discovery.schemas import DirectionEvidence, DirectionPrediction, canonical_digest
from causalbridge.evaluation.controlled_anm_check import frozen_settings
from causalbridge.evaluation.integration import COMPACT_PROTOCOL, build_native_packages, condition
from causalbridge.evaluation.scoring import score_controlled
from causalbridge.llm.predictor import direction_messages, predict_direction
from causalbridge.llm.responses_adapter import (
    NativeResponsesModel,
    ResponsesAdapter,
    load_project_key,
    strict_response_schema,
)

PILOT = {
    "controlled-mechanisms-v1": [
        "S001-d1",
        "S002-d1",
        "S004-d1",
        "S006-d1",
        "S007-d1",
        "S011-d1",
        "S013-d1",
    ],
    "causal-chambers-lt-v1": ["chambers-C03", "chambers-C14"],
    "sachs-cd3cd28-v1": ["sachs-Mek-Erk"],
}
DEFERRED = {"S009", "S014", "S016"}
UNSCORED = {"chambers-C12", "chambers-C13"}
MODEL = "gpt-5.6-luna"


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reference_ab(reference, selection_order):
    if sorted(selection_order) != [0, 1]:
        raise ValueError("Invalid selection permutation")
    if reference == "no_direction":
        return reference
    if reference not in {"first_to_second", "second_to_first"}:
        raise ValueError("Invalid runtime reference")
    cause = 0 if reference == "first_to_second" else 1
    return "A_to_B" if selection_order[0] == cause else "B_to_A"


def mapping_receipt(selected):
    return dict(
        case_id=selected.case_id,
        source_digest=selected.selection.source_digest,
        selection_to_ab=list(selected.selection.column_order),
        selection=selected.selection.model_dump(mode="json"),
    )


def validate_evidence(e3, e4):
    """Only E4 adds the authentic method result; no evaluator fields are allowed."""
    a, b = e3.model_dump(mode="json"), e4.model_dump(mode="json")
    assert a.pop("package") == "E3" and b.pop("package") == "E4"
    assert a.pop("method_result") is None and b.pop("method_result") is not None
    if a != b:
        raise ValueError("E3/E4 non-method evidence differs")
    forbidden = {
        "reference_direction",
        "causal_direction",
        "expected_anm",
        "expected_anm_reason",
        "label_reason",
        "source_group",
        "details",
        "suite_case",
        "original_to_runtime_column_order",
    }

    def visit(value):
        if isinstance(value, dict):
            if forbidden & value.keys():
                raise ValueError("Evaluator information in evidence")
            for v in value.values():
                visit(v)
        elif isinstance(value, (list, tuple)):
            for v in value:
                visit(v)

    visit(e3.model_dump(mode="json"))
    visit(e4.model_dump(mode="json"))


def prepare(root, *, schedules=None, reuse_root=None):
    root = Path(root)
    if root.exists():
        raise FileExistsError("Use a fresh pilot directory")
    root.mkdir(parents=True)
    spec, config = frozen_settings()
    prompt = condition("S1", COMPACT_PROTOCOL)
    requests, metadata, roster, datasets = [], [], [], {}
    schedules = PILOT if schedules is None else schedules
    expected_cases = sum(len(names) for names in schedules.values())
    for suite, names in schedules.items():
        suite_root = Path("data") / suite
        manifest, pairs, ids = load_runtime(suite_root)
        datasets[suite] = {
            str(p): file_hash(p)
            for p in [suite_root / "runtime/manifest.json", suite_root / "evaluator/records.json"]
        }
        datasets[suite].update(
            {str(suite_root / "runtime" / c.file): c.sha256 for c in manifest.cases}
        )
        # Dataset audit only: labels are never passed to the evidence builder or model.
        labels = {r["case_id"]: r for r in load_evaluator(suite_root, manifest, pairs, ids)}
        by_id = {p.case_id: p for p in pairs}
        for case_name, cid in ids.items():
            if case_name[:4] in DEFERRED:
                continue
            roster.append(
                dict(suite=suite, name=case_name, case_id=cid, scored=case_name not in UNSCORED)
            )
        saved = {
            c["suite_case"]: c
            for c in read(Path("artifacts/controlled-anm-check-v1") / (suite + ".json"))["cases"]
        }
        for name in names:
            cid = ids[name]
            selected = select_pair(by_id[cid], spec)
            if reuse_root is not None and (Path(reuse_root) / "anm" / cid).exists():
                import shutil

                shutil.copytree(Path(reuse_root) / "anm" / cid, root / "anm" / cid)
            packages = build_native_packages(selected, root / "anm" / cid, config)
            e3, e4 = packages[2].evidence, packages[3].evidence
            validate_evidence(e3, e4)
            artifacts = load_anm_artifacts(root / "anm" / cid)
            label = labels[cid]
            mapping = mapping_receipt(selected)
            generation_order = label["original_to_runtime_column_order"]
            selection_order = list(selected.selection.column_order)
            mapping["generation_to_runtime"] = generation_order
            mapping["generation_to_ab"] = [generation_order[i] for i in selection_order]
            gold = reference_ab(label["reference_direction"], selection_order)
            if label["causal_direction"] is not None:
                expected = "A_to_B" if mapping["generation_to_ab"][0] == 0 else "B_to_A"
                assert reference_ab(label["causal_direction"], selection_order) == expected
            write(root / "mappings" / (cid + ".json"), mapping)
            write(
                root / "packages" / (cid + ".json"), [p.model_dump(mode="json") for p in packages]
            )
            ref_kind = "abstention_control" if gold == "no_direction" else "direction"
            stratum = (
                "synthetic_" + ref_kind
                if suite.startswith("controlled")
                else ("chambers_" + ref_kind if suite.startswith("causal") else "sachs")
            )
            result = artifacts.result
            metadata.append(
                dict(
                    case_id=cid,
                    name=name,
                    suite=suite,
                    stratum=stratum,
                    reference=gold,
                    source_group=label["source_group"],
                    scored=name not in UNSCORED,
                    anm_direction=result.predicted_direction,
                    anm_status=result.status,
                    prior_summary=saved[name],
                    recomputed_margin=result.margin,
                    margin_difference=result.margin - saved[name]["margin"],
                    reuse="recomputed: prior summaries lack native request/sample/result bindings",
                )
            )
            for evidence in (e3, e4):
                requests.append(
                    dict(
                        trial_id=cid + "-" + evidence.package,
                        case_id=cid,
                        evidence=evidence.model_dump(mode="json"),
                        messages=direction_messages(evidence, prompt),
                        schema=DirectionPrediction.model_json_schema(),
                        prompt_condition=prompt.model_dump(mode="json"),
                    )
                )
    assert len(requests) == 2 * expected_cases
    assert len(metadata) == expected_cases and len(roster) == 98
    write(root / "requests.json", requests)
    write(root / "evaluator.json", metadata)
    write(root / "roster.json", roster)
    write(
        root / "protocol.json",
        dict(
            version="controlled-gpt-integration-pilot-v1",
            frozen_at_utc=datetime.now(UTC).isoformat(),
            model=dict(
                provider="openai-responses",
                model=MODEL,
                reasoning_effort="low",
                max_output_tokens=4096,
                strict_schema=True,
                temperature=None,
                seed=None,
                transport_retries=0,
                budget_usd=2.0,
                input_usd_per_mtok=0.2,
                output_usd_per_mtok=1.2,
            ),
            selection=spec.model_dump(mode="json"),
            anm_config=config.model_dump(mode="json"),
            prompt_condition=prompt.model_dump(mode="json"),
            local_schema=DirectionPrediction.model_json_schema(),
            provider_schema=strict_response_schema(DirectionPrediction.model_json_schema()),
            datasets=datasets,
            scheduled_case_count=expected_cases,
            request_count=2 * expected_cases,
            roster_count=98,
            scored_roster_count=96,
            unscored_stress=sorted(UNSCORED),
            deferred_mechanisms=sorted(DEFERRED),
            abstention_policy=(
                "null with abstained=true; no_direction rewards abstention separately"
            ),
            scoring="unweighted scheduled-case correct/wrong yields, coverage, selective accuracy; "
            "failures never count as abstentions; no pooling across strata",
            checker="initial predictions preserved; no checker filtering or experimental checker",
            caveats=[
                "exploratory",
                "prior ANM outcomes inspected",
                "synthetic generators revised after ANM inspection",
                "shared rows within external suites",
                "semantic descriptions retained",
                "C12/C13 unscored; C14 independent assigned settings",
            ],
        ),
    )
    # Seal all inputs, native ANM artifacts and owning source before paid requests.
    hashes = {
        str(p.relative_to(root)): file_hash(p) for p in sorted(root.rglob("*")) if p.is_file()
    }
    source_hashes = {str(p): file_hash(p) for p in sorted(Path("src/causalbridge").rglob("*.py"))}
    write(
        root / "freeze.json",
        dict(
            files=hashes,
            sources=source_hashes,
            protocol_digest=canonical_digest(read(root / "protocol.json")),
        ),
    )
    return verify(root)


def verify(root):
    root = Path(root)
    freeze = read(root / "freeze.json")
    for name, sha in freeze["files"].items():
        if file_hash(root / name) != sha:
            raise ValueError("Frozen input modified: " + name)
    for name, sha in freeze["sources"].items():
        if file_hash(name) != sha:
            raise ValueError("Frozen source modified: " + name)
    protocol = read(root / "protocol.json")
    for files in protocol["datasets"].values():
        for name, sha in files.items():
            if file_hash(name) != sha:
                raise ValueError("Frozen dataset modified: " + name)
    requests = read(root / "requests.json")
    expected_requests = protocol.get("request_count", 20)
    assert len(requests) == expected_requests
    assert len({r["trial_id"] for r in requests}) == expected_requests
    for req in requests:
        evidence = DirectionEvidence.model_validate(req["evidence"])
        prompt = condition("S1", COMPACT_PROTOCOL)
        if req["messages"] != direction_messages(evidence, prompt):
            raise ValueError("Frozen prompt mismatch")
    for cid in {r["case_id"] for r in requests}:
        pair = [
            DirectionEvidence.model_validate(r["evidence"]) for r in requests if r["case_id"] == cid
        ]
        validate_evidence(*pair)
    return dict(
        frozen_files=len(freeze["files"]),
        source_files=len(freeze["sources"]),
        requests=expected_requests,
        cases=expected_requests // 2,
        freeze_sha256=file_hash(root / "freeze.json"),
    )


def execute(root, key_file):
    root = Path(root)
    verification = verify(root)
    if (root / "provider-native").exists() or (root / "predictions").exists():
        raise FileExistsError("Pilot already attempted; no automatic retry or resume")
    load_project_key(Path(key_file))
    transport = ResponsesAdapter(
        model=MODEL, reasoning_effort="low", budget_usd=2, artifact_dir=root / "provider-native"
    )
    model = NativeResponsesModel(transport)
    write(
        root / "execution-start.json",
        dict(verification=verification, utc=datetime.now(UTC).isoformat()),
    )
    try:
        for req in read(root / "requests.json"):
            evidence = DirectionEvidence.model_validate(req["evidence"])
            prediction = predict_direction(evidence, condition("S1", COMPACT_PROTOCOL), model)
            write(
                root / "predictions" / (req["trial_id"] + ".json"),
                prediction.model_dump(mode="json"),
            )
            print(req["trial_id"], prediction.failure_stage or "captured", flush=True)
            if prediction.failure_stage == "generate":
                raise RuntimeError(
                    "Generation failure; inspect saved native response before proceeding"
                )
    finally:
        write(
            root / "usage.json",
            dict(
                calls=transport.calls,
                attempts=transport.attempts,
                input_and_output_cost_usd=transport.spent_usd,
                invoice_verified=False,
                cap_usd=2,
                automatic_retries=0,
            ),
        )
    return analyze(root)


def analyze(root):
    root = Path(root)
    verification = verify(root)
    rows = []
    for case in read(root / "evaluator.json"):
        base = {k: case[k] for k in ("case_id", "name", "stratum", "reference", "scored")}
        failed = case["anm_status"] != "ok"
        rows.append(
            dict(
                **base,
                baseline="ANM",
                direction=None if failed else case["anm_direction"],
                failure=failed,
            )
        )
        for arm in ("E3", "E4"):
            p = read(root / "predictions" / (case["case_id"] + "-" + arm + ".json"))
            failed = p["failure_stage"] is not None
            rows.append(
                dict(
                    **base,
                    baseline=arm,
                    direction=None if failed else p["prediction"]["predicted_direction"],
                    failure=failed,
                )
            )
    groups = defaultdict(list)
    for row in rows:
        if row["scored"]:
            groups[(row["stratum"], row["baseline"])].append(row)
    metrics = [dict(stratum=s, baseline=b, **score_controlled(v)) for (s, b), v in groups.items()]
    write(root / "case-results.json", rows)
    write(root / "metrics.json", metrics)
    usage_records = [read(p) for p in sorted((root / "provider-native").glob("attempt-*.json"))]
    usage = [json.loads(r["body"])["usage"] for r in usage_records if r.get("http_status") == 200]
    inp = sum(u["input_tokens"] for u in usage)
    out = sum(u["output_tokens"] for u in usage)
    reasoning = sum(u.get("output_tokens_details", {}).get("reasoning_tokens", 0) for u in usage)
    result = dict(
        verification=verification,
        predictions=len(rows) - 10,
        failures=sum(r["failure"] for r in rows),
        input_tokens=inp,
        output_tokens_including_reasoning=out,
        reasoning_tokens=reasoning,
        token_cost_usd=(inp * 0.2 + out * 1.2) / 1e6,
        invoice_verified=False,
        pilot_complete=len(rows) == 30 and len(usage_records) == 20,
    )
    write(root / "summary.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "verify", "execute"])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--key-file", type=Path, default=Path(".env"))
    args = parser.parse_args()
    if args.action == "prepare":
        result = prepare(args.output)
    elif args.action == "verify":
        result = verify(args.output)
    else:
        result = execute(args.output, args.key_file)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
