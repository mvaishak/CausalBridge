"""Complete the approved frozen baseline roster, reusing all pilot generations."""

import argparse
import json
import shutil
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from causalbridge.discovery.schemas import DirectionEvidence, DirectionPrediction
from causalbridge.evaluation import controlled_pilot as pilot
from causalbridge.evaluation.integration import COMPACT_PROTOCOL, condition
from causalbridge.evaluation.scoring import score_controlled
from causalbridge.llm.predictor import direction_messages, predict_direction
from causalbridge.llm.responses_adapter import (
    NativeResponsesModel,
    ResponsesAdapter,
    load_project_key,
    responses_usage_cost,
    strict_response_schema,
)


def output_text(body):
    return body.get("output_text") or "".join(
        part.get("text", "")
        for item in body.get("output", [])
        for part in item.get("content", [])
        if part.get("type") == "output_text"
    )


def audit_pilot(root):
    """Verify immutable pilot bytes and prove reuse under current scientific contracts."""
    root = Path(root)
    for name, sha in pilot.read(root / "SHA256SUMS.json").items():
        if pilot.file_hash(root / name) != sha:
            raise ValueError("Pilot archive changed: " + name)
    frozen = pilot.read(root / "freeze.json")
    for name, sha in frozen["files"].items():
        if pilot.file_hash(root / name) != sha:
            raise ValueError("Pilot frozen input changed: " + name)
    for name, sha in frozen["sources"].items():
        if pilot.file_hash(root / "source-snapshot" / name) != sha:
            raise ValueError("Pilot executed source snapshot changed: " + name)
    charge = 0
    c03_origin = None
    for i, req in enumerate(pilot.read(root / "requests.json"), 1):
        evidence = DirectionEvidence.model_validate(req["evidence"])
        if direction_messages(evidence, condition("S1", COMPACT_PROTOCOL)) != req["messages"]:
            raise ValueError("Scientific prompt changed")
        if DirectionPrediction.model_json_schema() != req["schema"]:
            raise ValueError("Local output contract changed")
        native = pilot.read(root / "provider-native" / f"attempt-{i:02d}.json")
        expected = ResponsesAdapter.payload(
            dict(
                messages=req["messages"],
                format=strict_response_schema(req["schema"]),
                options=dict(num_predict=4096),
            ),
            pilot.MODEL,
            "low",
        )
        if native["request"] != expected:
            raise ValueError("Delivered scientific payload changed")
        body = json.loads(native["body"])
        execution = pilot.read(root / "predictions" / (req["trial_id"] + ".json"))
        if execution["generation"]["text"] != output_text(body):
            raise ValueError("Provider output was transformed")
        charge += responses_usage_cost(body["usage"])
        if req["trial_id"] == "D4001-E4":
            candidate = DirectionPrediction.model_validate_json(output_text(body))
            assert candidate.package_digest != evidence.package_digest
            assert candidate.case_id == evidence.case_id
            assert execution["failure_stage"] == "binding"
            c03_origin = "model_generated_invalid_binding"
    return dict(
        reusable_predictions=20,
        c03_failure_origin=c03_origin,
        pilot_charge_usd=charge,
        pilot_freeze_sha256=pilot.file_hash(root / "freeze.json"),
        scientific_payloads_unchanged=True,
    )


def prepare(root, pilot_root):
    root, pilot_root = Path(root), Path(pilot_root)
    audit = audit_pilot(pilot_root)
    roster = pilot.read(pilot_root / "roster.json")
    assert len(roster) == 98 and sum(c["scored"] for c in roster) == 96
    schedule = defaultdict(list)
    for c in roster:
        schedule[c["suite"]].append(c["name"])
    # Cached pilot native fits are validated by the existing native package builder.
    pilot.prepare(root, schedules=schedule, reuse_root=pilot_root)
    old = {r["trial_id"]: r for r in pilot.read(pilot_root / "requests.json")}
    for req in pilot.read(root / "requests.json"):
        if req["trial_id"] in old and req != old[req["trial_id"]]:
            raise ValueError("Pilot evidence/prompt no longer comparable")
    shutil.copytree(pilot_root / "predictions", root / "predictions")
    shutil.copytree(pilot_root / "provider-native", root / "provider-native")
    reused = {
        str(p.relative_to(root)): pilot.file_hash(p)
        for folder in ("predictions", "provider-native")
        for p in sorted((root / folder).glob("*.json"))
    }
    pilot.write(
        root / "reuse.json", dict(pilot_root=str(pilot_root.resolve()), audit=audit, files=reused)
    )
    pilot.write(
        root / "completion-config.json",
        dict(
            version="controlled-baselines-completion-v1",
            total_cases=98,
            scored_cases=96,
            stress_cases=2,
            total_llm_cells=196,
            reused_llm_cells=20,
            new_llm_calls=176,
            cumulative_cap_usd=2,
            pilot_charge_usd=audit["pilot_charge_usd"],
            accounting_change_only=True,
            scientific_configuration_changed=False,
            unscored_categories=["chambers-C12", "chambers-C13"],
        ),
    )
    # Additional completion/reuse seals supplement the original scientific input freeze.
    pilot.write(
        root / "completion-freeze.json",
        dict(
            files={
                name: pilot.file_hash(root / name)
                for name in ("freeze.json", "reuse.json", "completion-config.json")
            }
        ),
    )
    return verify(root)


def verify(root):
    root = Path(root)
    out = pilot.verify(root)
    for name, sha in pilot.read(root / "completion-freeze.json")["files"].items():
        if pilot.file_hash(root / name) != sha:
            raise ValueError("Completion freeze changed: " + name)
    for name, sha in pilot.read(root / "reuse.json")["files"].items():
        if pilot.file_hash(root / name) != sha:
            raise ValueError("Reused pilot record changed: " + name)
    cases = pilot.read(root / "evaluator.json")
    assert len(cases) == 98 and sum(c["scored"] for c in cases) == 96
    assert {c["name"] for c in cases if not c["scored"]} == pilot.UNSCORED
    return out


def execute(root, key_file):
    root = Path(root)
    verification = verify(root)
    if (root / "execution-start.json").exists():
        raise FileExistsError("Completion already attempted; no automatic retry or resume")
    reuse = pilot.read(root / "reuse.json")
    reused = {Path(p).stem for p in reuse["files"] if p.startswith("predictions/")}
    load_project_key(Path(key_file))
    transport = ResponsesAdapter(
        model=pilot.MODEL,
        reasoning_effort="low",
        budget_usd=2,
        artifact_dir=root / "provider-native",
    )
    transport.spent_usd = reuse["audit"]["pilot_charge_usd"]
    transport.calls = 20
    transport.attempts = 20
    model = NativeResponsesModel(transport)
    pilot.write(
        root / "execution-start.json",
        dict(
            verification=verification,
            utc=datetime.now(UTC).isoformat(),
            reused_trials=sorted(reused),
            cumulative_spend_before_new_calls=transport.spent_usd,
        ),
    )
    try:
        for req in pilot.read(root / "requests.json"):
            if req["trial_id"] in reused:
                continue
            pred = predict_direction(
                DirectionEvidence.model_validate(req["evidence"]),
                condition("S1", COMPACT_PROTOCOL),
                model,
            )
            pilot.write(
                root / "predictions" / (req["trial_id"] + ".json"), pred.model_dump(mode="json")
            )
            print(req["trial_id"], pred.failure_stage or "captured", flush=True)
            if pred.failure_stage == "generate":
                raise RuntimeError("Generation failure: inspect native record; no automatic retry")
    finally:
        pilot.write(
            root / "usage.json",
            dict(
                total_calls=transport.calls,
                new_calls=transport.calls - 20,
                attempts=transport.attempts,
                total_charge_usd=transport.spent_usd,
                invoice_verified=False,
                cap_usd=2,
                retries=0,
            ),
        )
    return analyze(root)


def analyze(root):
    root = Path(root)
    verification = verify(root)
    cases = pilot.read(root / "evaluator.json")
    rows = []
    for case in cases:
        stratum = case["stratum"] if case["scored"] else "chambers_stress"
        base = dict(
            case_id=case["case_id"],
            name=case["name"],
            suite=case["suite"],
            stratum=stratum,
            reference=case["reference"],
            scored=case["scored"],
            source_group=case["source_group"],
        )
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
            execution = pilot.read(root / "predictions" / (case["case_id"] + "-" + arm + ".json"))
            failed = execution["failure_stage"] is not None
            rows.append(
                dict(
                    **base,
                    baseline=arm,
                    direction=None if failed else execution["prediction"]["predicted_direction"],
                    failure=failed,
                    failure_stage=execution["failure_stage"],
                )
            )
    groups = defaultdict(list)
    mechanisms = defaultdict(list)
    for row in rows:
        if row["scored"]:
            groups[(row["stratum"], row["baseline"])].append(row)
            if row["suite"] == "controlled-mechanisms-v1":
                mechanisms[(row["name"][:4], row["baseline"])].append(row)
    metrics = [dict(stratum=s, baseline=b, **score_controlled(rs)) for (s, b), rs in groups.items()]
    mechanism_metrics = [
        dict(mechanism=m, baseline=b, **score_controlled(rs)) for (m, b), rs in mechanisms.items()
    ]
    transitions = []
    for case in cases:
        rs = {r["baseline"]: r for r in rows if r["case_id"] == case["case_id"]}
        transitions.append(
            dict(
                case_id=case["case_id"],
                name=case["name"],
                scored=case["scored"],
                stratum=rs["E3"]["stratum"],
                reference=case["reference"],
                **rs,
            )
        )
    native = sorted((root / "provider-native").glob("attempt-*.json"))
    usages = [json.loads(pilot.read(p)["body"])["usage"] for p in native]
    charge = sum(responses_usage_cost(u) for u in usages)
    summary = dict(
        verification=verification,
        total_calls=len(native),
        new_calls=len(native) - 20,
        cases=len(cases),
        scored_cases=96,
        stress_cases=2,
        failures=sum(r["failure"] for r in rows),
        total_charge_usd=charge,
        invoice_verified=False,
        input_tokens=sum(u["input_tokens"] for u in usages),
        output_tokens=sum(u["output_tokens"] for u in usages),
        reasoning_tokens=sum(
            u.get("output_tokens_details", {}).get("reasoning_tokens", 0) for u in usages
        ),
    )
    assert len(native) == 196 and len(rows) == 294 and charge < 2
    pilot.write(root / "case-results.json", rows)
    pilot.write(root / "stress-results.json", [r for r in rows if not r["scored"]])
    pilot.write(root / "metrics.json", metrics)
    pilot.write(root / "mechanism-metrics.json", mechanism_metrics)
    pilot.write(root / "paired-transitions.json", transitions)
    pilot.write(root / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "verify", "execute"])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--pilot", type=Path, default=Path("artifacts/controlled-gpt-pilot-20261208-01")
    )
    parser.add_argument("--key-file", type=Path, default=Path(".env"))
    args = parser.parse_args()
    if args.action == "prepare":
        result = prepare(args.output, args.pilot)
    elif args.action == "verify":
        result = verify(args.output)
    else:
        result = execute(args.output, args.key_file)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
