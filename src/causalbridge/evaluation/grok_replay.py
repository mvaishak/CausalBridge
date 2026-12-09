"""Offline replay of the Grok replication, including exact GPT-input and reuse checks."""

import argparse
import hashlib
import json
import tarfile
from itertools import combinations
from pathlib import Path

from causalbridge.discovery.schemas import DirectionPrediction, canonical_digest
from causalbridge.evaluation.diagnostic_analysis import outcome, paired_comparison, summarize
from causalbridge.evaluation.diagnostic_protocol import pilot_source, read, write
from causalbridge.evaluation.diagnostic_runtime import decode
from causalbridge.evaluation.hosted_replay import ABLATION, CUE, Bundle, require
from causalbridge.llm.api_client import APIModel, APIModelConfig, billed_output_tokens
from causalbridge.llm.parser import parse_json

GROK = Path("artifacts/grok-replication-20261208-01")
GROK_REASONING = Path("artifacts/grok-reasoning-replication-20261208-01")


def legacy_qwen_evidence():
    """Descriptive legacy S0 comparison; prompts/output contract differ from hosted v3."""
    cases, starts = pilot_source()
    by_case = {c["case_id"]: c for c in cases}
    archive = Path("artifacts/qwen3-thinking-ablation-8192-4096-01/run-records.tar.gz")
    require(
        hashlib.sha256(archive.read_bytes()).hexdigest()
        == read(archive.parent / "manifest.json")["sha256"],
        "Legacy Qwen archive checksum mismatch",
    )
    rows = []
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar.getmembers():
            if not member.isfile() or any(p.startswith("._") for p in member.name.split("/")):
                continue
            if (
                "/full/" not in member.name
                or not member.name.endswith(".json")
                or member.name.endswith(("manifest.json", ".request.json"))
            ):
                continue
            r = json.load(tar.extractfile(member))
            if r["style"] != "S0" or r["package"] not in ("E1", "E2", "E3"):
                continue
            case = by_case[r["case_id"]]
            p = r["prediction"]
            raw = json.loads(r["raw_response"])
            source = starts[r["case_id"], r["package"], "S0"]
            require(
                r["request"]["messages"] == source["messages"]
                and r["request"]["format"] == source["output_schema"],
                "Legacy Qwen prompt mismatch",
            )
            if p:
                require(
                    parse_json(raw["message"]["content"], DirectionPrediction).model_dump(
                        mode="json"
                    )
                    == p,
                    "Legacy Qwen output mismatch",
                )
            checker = r["checker"]
            rows.append(
                {
                    "case_id": r["case_id"],
                    "arm": {
                        "E1": "names_only",
                        "E2": "anonymous_measurements",
                        "E3": "names_and_measurements",
                    }[r["package"]],
                    "think": r["think"],
                    "weight": case["weight"],
                    "gold": case["gold"],
                    "source_group": case["source_group"],
                    "prediction": p,
                    "failure": r["failure"],
                    "outcome": outcome(p, r["failure"], case["gold"]),
                    "released": bool(checker and checker["release"]),
                    "rejected": bool(checker and checker["status"] != "pass"),
                }
            )
    require(len(rows) == 102, "Legacy Qwen ablation schedule mismatch")
    return [
        {
            "configuration": "legacy_qwen_S0_thinking_" + ("on" if think else "off"),
            "condition": arm,
            "comparability": "Legacy prompt/schema/checker differ; descriptive reference only",
            **summarize([r for r in rows if r["think"] == think and r["arm"] == arm]),
        }
        for think in (False, True)
        for arm in ("names_only", "anonymous_measurements", "names_and_measurements")
    ]


def replay_grok(path=GROK, *, reasoning=False):
    bundle = Bundle(path)
    source_cue = Bundle(CUE)
    source_ablation = Bundle(ABLATION)
    try:
        members = bundle.verify_hashes()
        manifest = bundle.json("manifest.json")
        if not reasoning:
            frozen_eval = bundle.json("ablation/plan/evaluator-as-frozen.json")
            require(
                canonical_digest(frozen_eval)
                == manifest["planned_experiments"]["ablation"]["original_frozen_evaluator_digest"],
                "Original evaluator provenance mismatch",
            )
        expected_model = "grok-4.20-0309-reasoning" if reasoning else "grok-4.20-0309-non-reasoning"
        cfg = APIModelConfig.model_validate(bundle.json("arunima-track-a-config.json")).model_copy(
            update={"max_transport_retries": 0}
        )
        require(
            cfg.provider == "xai"
            and cfg.model == expected_model
            and cfg.temperature == 0
            and cfg.seed == 261
            and cfg.reasoning_effort is None
            and cfg.max_output_tokens == 4096
            and cfg.strict_schema is False,
            "Grok config mismatch",
        )
        model = APIModel(cfg)
        unique = {}
        panels = {}
        metrics = []
        transitions = []
        cue_bindings = {}
        for kind, source in [("cue", source_cue), ("ablation", source_ablation)]:
            requests = bundle.json(kind + "/plan/requests.json")
            metadata = bundle.json(kind + "/plan/evaluator.json")
            frozen = manifest["planned_experiments"][kind]
            require(
                canonical_digest(requests) == frozen["requests_digest"]
                and canonical_digest(metadata) == frozen["evaluator_digest"],
                "Grok plan binding mismatch",
            )
            expected_req = source.json("plan/requests.json")
            expected_meta = source.json("plan/evaluator.json")
            saved = bundle.json(kind + "/observations.json")
            native = {}
            for name in bundle.names(kind + "/provider-native"):
                n = bundle.json(name)
                body = json.loads(n["body"])
                native[body["id"]] = (n, body)
            rows = []
            for req, meta, original, original_meta, row in zip(
                requests, metadata, expected_req, expected_meta, saved, strict=True
            ):
                expected = {**original["payload"], "model": cfg.model}
                require(req["payload"] == expected, "Grok evidence/prompt differs from GPT")
                require(
                    all(
                        meta[k] == original_meta[k]
                        for k in (
                            "case_id",
                            "arm",
                            "gold",
                            "weight",
                            "source_group",
                            "cue_direction",
                        )
                    ),
                    "Evaluator mapping drift",
                )
                require(
                    req["trial_id"]
                    == meta["trial_id"]
                    == canonical_digest({"case_id": meta["case_id"], "payload": expected}),
                    "Grok trial identity mismatch",
                )
                ident = req["trial_id"].split(":")[-1] + ".json"
                raw = bundle.json(kind + "/raw/" + ident)
                rec = bundle.json(kind + "/records/" + ident)
                require(
                    rec["request_digest"] == canonical_digest(expected)
                    and rec["raw_digest"] == canonical_digest(raw),
                    "Grok raw binding mismatch",
                )
                p = c = None
                try:
                    p, c = decode(raw, expected, cfg.model)
                except (ValueError, KeyError, TypeError):
                    require(bool(rec["failure"]), "Unaccounted Grok parse failure")
                require(
                    p == rec["prediction"] and c == rec["checker"], "Grok parser/checker mismatch"
                )
                generation = bundle.json(kind + "/generations/" + ident)
                final = json.loads(generation["raw_response"])["final"]
                n, b = native[final["id"]]
                require(
                    n["request"] == model.payload(expected["messages"], expected["format"])
                    and n["endpoint"] == cfg.base_url + "/chat/completions",
                    "Native Grok config mismatch",
                )
                require(
                    n["http_status"] == 200
                    and b == final
                    and b["model"] == cfg.model
                    and b["choices"][0]["finish_reason"] == "stop",
                    "Native Grok response mismatch",
                )
                normalized = json.loads(raw["body"])
                require(
                    generation["output_tokens"] == billed_output_tokens(b["usage"], "xai")
                    and normalized["eval_count"] == billed_output_tokens(b["usage"], "xai"),
                    "Billed reasoning token accounting mismatch",
                )
                require(
                    b["choices"][0]["message"]["content"]
                    == normalized["message"]["content"]
                    == generation["text"],
                    "Native Grok final content mismatch",
                )
                result = {
                    **meta,
                    "prediction": p,
                    "checker": c,
                    "failure": rec["failure"],
                    "outcome": outcome(p, rec["failure"], meta["gold"]),
                    "rejected": bool(c and not c["passed"]),
                    "released": bool(c and c["release"]),
                }
                require(all(row[k] == result[k] for k in result), "Published Grok row mismatch")
                rows.append(result)
                if b["id"] in unique:
                    require(unique[b["id"]] == b, "Reused native response differs")
                unique[b["id"]] = b
                if kind == "cue" and meta["arm"] == "no_diagnostic":
                    cue_bindings[meta["case_id"]] = (req, raw, rec, generation)
                if kind == "ablation" and meta["arm"] == "names_and_measurements":
                    require(
                        (req, raw, rec, generation) == cue_bindings[meta["case_id"]],
                        "Combined-input reuse differs from cue baseline",
                    )
            arms = list(dict.fromkeys(m["arm"] for m in metadata))
            panel_metrics = []
            require(len(rows) == (85 if kind == "cue" else 51), "Grok schedule mismatch")
            for arm in arms:
                cell = [r for r in rows if r["arm"] == arm]
                s = summarize(cell)
                cues = [r for r in cell if r["cue_direction"] is not None]
                s["cue_following"] = {
                    "numerator": sum(
                        r["prediction"] is not None
                        and r["prediction"]["predicted_direction"] == r["cue_direction"]
                        for r in cues
                    ),
                    "denominator": len(cues),
                }
                panel_metrics.append({"condition": arm, **s})
            require(
                panel_metrics == bundle.json(kind + "/metrics.json"), "Grok metric replay differs"
            )
            metrics.extend(
                {
                    "experiment": kind,
                    "configuration": "grok_reasoning_default"
                    if reasoning
                    else "grok_non_reasoning",
                    **m,
                }
                for m in panel_metrics
            )
            cfg0 = read("configs/diagnostic-investigation-v3.json")
            for left, right in combinations(arms, 2):
                transitions.append(
                    {"experiment": kind, **paired_comparison(rows, left, right, False, cfg0)}
                )
            panels[kind] = rows
        require(len(unique) == 119, "Unique Grok experimental count mismatch")
        probe = bundle.json(
            "compatibility-probe-default.json" if reasoning else "compatibility-probe-02.json"
        )
        if reasoning:
            low = bundle.json("compatibility-probe-low.json")
            require(
                low["http_status"] == 400
                and "does not support" in low["body"]
                and "reasoningEffort" in low["body"]
                and low["request"] == {**probe["request"], "reasoning_effort": "low"},
                "Unsupported low-effort probe evidence missing",
            )
            require(
                probe["request"]
                == model.payload(
                    bundle.json("probe-request.json")["messages"],
                    bundle.json("probe-request.json")["format"],
                ),
                "Reasoning probe configuration mismatch",
            )
        probe_final = json.loads(probe["body"])
        require(
            probe_final["model"] == cfg.model
            and probe_final["choices"][0]["finish_reason"] == "stop",
            "Probe identity/completion mismatch",
        )
        all_usage = [b["usage"] for b in unique.values()] + [probe_final["usage"]]
        uncached = sum(
            (u["prompt_tokens"] * 1.25 + billed_output_tokens(u, "xai") * 2.5) / 1e6
            for u in all_usage
        )
        if reasoning:
            require(
                sum(
                    u.get("completion_tokens_details", {}).get("reasoning_tokens", 0)
                    for u in all_usage
                )
                > 0,
                "Reasoning model produced no reported reasoning tokens",
            )
        provider_ticks = sum(u["cost_in_usd_ticks"] for u in all_usage)
        cached = sum(u.get("prompt_tokens_details", {}).get("cached_tokens", 0) for u in all_usage)
        require(
            abs(uncached - manifest["grok_cost_including_probe_usd"]) < 1e-10, "Grok spend mismatch"
        )
        return {
            "metrics": metrics,
            "paired_transitions": transitions,
            "cue_rows": panels["cue"],
            "ablation_rows": panels["ablation"],
            "unique_experimental_calls": 119,
            "combined_reuses": 17,
            "verified_members": members,
            "provider_cost_in_usd_ticks": provider_ticks,
            "provider_reported_cost_usd": provider_ticks / 10_000_000_000,
            "uncached_rate_estimate_usd": uncached,
            "cache_adjusted_estimate_usd": uncached - cached * (1.25 - 0.20) / 1e6,
            "cached_input_tokens": cached,
            "input_tokens": sum(u["prompt_tokens"] for u in all_usage),
            "output_tokens": sum(billed_output_tokens(u, "xai") for u in all_usage),
            "visible_completion_tokens": sum(u["completion_tokens"] for u in all_usage),
            "reasoning_tokens": sum(
                u.get("completion_tokens_details", {}).get("reasoning_tokens", 0) for u in all_usage
            ),
            "legacy_qwen_evidence": legacy_qwen_evidence(),
        }
    finally:
        bundle.close()
        source_cue.close()
        source_ablation.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bundle", type=Path)
    ap.add_argument("--reasoning", action="store_true")
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    result = replay_grok(
        a.bundle or (GROK_REASONING if a.reasoning else GROK), reasoning=a.reasoning
    )
    a.output.mkdir(parents=True, exist_ok=False)
    write(a.output / "grok.json", result)
    for m in result["metrics"]:
        print(m["experiment"], m["condition"], m["counts"])
    print("Grok estimated cost including probe:", result["uncached_rate_estimate_usd"])


if __name__ == "__main__":
    main()
