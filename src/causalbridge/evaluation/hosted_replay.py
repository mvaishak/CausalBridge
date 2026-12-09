"""Offline verification and rescoring of the frozen hosted research bundles. No API calls."""

import argparse
import hashlib
import json
import tarfile
from collections import Counter
from itertools import combinations
from pathlib import Path

from causalbridge.discovery.schemas import canonical_digest
from causalbridge.evaluation.diagnostic_analysis import outcome, paired_comparison, summarize
from causalbridge.evaluation.diagnostic_protocol import pilot_source, read, request_payload, write
from causalbridge.evaluation.diagnostic_runtime import decode
from causalbridge.llm.responses_adapter import ResponsesAdapter

CUE = Path("artifacts/hosted-cue-cohort-20261208-135324")
ABLATION = Path("artifacts/hosted-evidence-ablation-20261208-140226")
MODEL = "gpt-5.6-luna"


class Bundle:
    """Read an unpacked snapshot or the repository's checked, compressed snapshot."""

    def __init__(self, path):
        self.path = Path(path)
        self.tar = None
        if not (self.path / "raw").is_dir():
            manifest = read(self.path / "archive-manifest.json")
            archive = self.path / manifest["archive"]
            if hashlib.sha256(archive.read_bytes()).hexdigest() != manifest["sha256"]:
                raise ValueError("Archive checksum mismatch")
            self.tar = tarfile.open(archive, "r:gz")

    def data(self, name):
        if self.tar is None:
            return (self.path / name).read_bytes()
        return self.tar.extractfile(name).read()

    def json(self, name):
        return json.loads(self.data(name))

    def names(self, prefix):
        if self.tar is None:
            return sorted(
                str(p.relative_to(self.path)) for p in (self.path / prefix).glob("*.json")
            )
        return sorted(
            m.name
            for m in self.tar.getmembers()
            if m.isfile() and m.name.startswith(prefix + "/") and m.name.endswith(".json")
        )

    def verify_hashes(self):
        hashes = self.json("SHA256SUMS.json")
        for name, digest in hashes.items():
            if hashlib.sha256(self.data(name)).hexdigest() != digest:
                raise ValueError("Snapshot member checksum mismatch: " + name)
        return len(hashes)

    def close(self):
        if self.tar is not None:
            self.tar.close()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def historical_metrics(bundle, cfg):
    """Replay successful historical Qwen cells; retain the one failed cell separately."""
    history = bundle.json("historical-observations.json")
    archive = Path("artifacts/diagnostic-v3/cue-investigation-v3-7d4a408-complete-01.tar.gz")
    prefix = "runs/cue-v3-full-live-7d4a408-01/"
    with tarfile.open(archive, "r:gz") as tar:
        requests = json.load(tar.extractfile(prefix + "requests.json"))
        by_id = {r["trial_id"]: r for r in requests}
        require(
            history
            == json.load(tar.extractfile("runs/cue-v3-analysis-7d4a408-01/case-results.json")),
            "Historical rows differ from original archive",
        )
        for row in history:
            ident = row["trial_id"].split(":")[-1]
            raw = json.load(tar.extractfile(prefix + "raw/" + ident + ".json"))
            rec = json.load(tar.extractfile(prefix + "records/" + ident + ".json"))
            require(rec["raw_digest"] == canonical_digest(raw), "Historical raw binding mismatch")
            try:
                p, c = decode(raw, by_id[row["trial_id"]]["payload"], cfg["model"])
            except (ValueError, KeyError, TypeError):
                require(
                    bool(row["failure"]) and bool(rec["failure"]), "Unaccounted historical failure"
                )
            else:
                require(
                    not row["failure"] and p == row["prediction"] and c == row["checker"],
                    "Historical decoder mismatch",
                )
    require(len(history) == 170, "Historical schedule mismatch")
    result = []
    saved = bundle.json("condition-metrics.json")
    for think, name in [(False, "qwen_thinking_off"), (True, "qwen_thinking_on")]:
        for arm in cfg["conditions"]:
            metric = summarize([r for r in history if r["think"] == think and r["arm"] == arm])
            old = next(m for m in saved if m["configuration"] == name and m["condition"] == arm)
            require(all(old[k] == v for k, v in metric.items()), "Historical metric mismatch")
            result.append({"configuration": name, "condition": arm, **metric})
    return result


def replay(path, kind):
    bundle = Bundle(path)
    try:
        members = bundle.verify_hashes()
        requests = bundle.json("plan/requests.json")
        metadata = bundle.json("plan/evaluator.json")
        manifest = bundle.json("plan/manifest.json")
        require(
            canonical_digest(requests) == manifest["requests_digest"], "Request digest mismatch"
        )
        require(
            canonical_digest(metadata) == manifest["evaluator_digest"], "Evaluator digest mismatch"
        )
        cases, starts = pilot_source()
        case_index = {c["case_id"]: c for c in cases}
        cfg = read("configs/diagnostic-investigation-v3.json")
        native = {}
        for name in bundle.names("provider-native"):
            n = bundle.json(name)
            b = json.loads(n["body"])
            native[b["id"]] = (n, b)
        rows = []
        new_usage = []
        all_usage = []
        cells = set()
        copied = 0
        for req, meta in zip(requests, metadata, strict=True):
            cid, arm = meta["case_id"], meta["arm"]
            case = case_index[cid]
            require((cid, arm) not in cells, "Duplicate factorial cell")
            cells.add((cid, arm))
            require(
                meta["gold"] == case["gold"]
                and meta["weight"] == case["weight"]
                and meta["source_group"] == case["source_group"],
                "Evaluator mapping mismatch",
            )
            expected = request_payload(case, arm if kind == "cue" else "no_diagnostic", False, cfg)
            expected["model"] = MODEL
            if kind == "ablation" and arm != "names_and_measurements":
                require(arm in ("names_only", "anonymous_measurements"), "Unknown ablation arm")
                e = starts[cid, "E1" if arm == "names_only" else "E2", "S0"]["package"]["evidence"]
                user = json.loads(expected["messages"][1]["content"])
                user["evidence"] = {
                    k: e[k] for k in ("variable_labels", "units", "display_rows", "summary")
                }
                expected["messages"][1]["content"] = json.dumps(
                    user, sort_keys=True, allow_nan=False
                )
                expected["messages"][0]["content"] = expected["messages"][0]["content"].replace(
                    "using the supplied names and measurements.",
                    "using the supplied evidence. Null evidence fields are unavailable.",
                )
            require(req["payload"] == expected, "Model-facing evidence or instructions changed")
            ident = req["trial_id"].split(":")[-1]
            require(
                req["trial_id"]
                == meta["trial_id"]
                == canonical_digest({"case_id": cid, "payload": expected}),
                "Trial identity mismatch",
            )
            raw = bundle.json("raw/" + ident + ".json")
            rec = bundle.json("records/" + ident + ".json")
            require(
                rec["request_digest"] == canonical_digest(expected)
                and rec["raw_digest"] == canonical_digest(raw),
                "Record binding mismatch",
            )
            p, c = decode(raw, expected, MODEL)
            require(
                p == rec["prediction"] and c == rec["checker"] and rec["failure"] is None,
                "Stored prediction differs from raw replay",
            )
            body = json.loads(raw["body"])
            n, b = native[body["provider_response_id"]]
            require(
                n["request"] == ResponsesAdapter.payload(expected, MODEL, "low"),
                "Native request/configuration mismatch",
            )
            text = "".join(
                part.get("text", "")
                for item in b["output"]
                for part in item.get("content", [])
                if part.get("type") == "output_text"
            )
            require(
                b["status"] == "completed"
                and b["model"] == MODEL
                and text == body["message"]["content"]
                and b["usage"] == body["usage"],
                "Native response/output mismatch",
            )
            user = json.loads(expected["messages"][1]["content"])
            cue = user["external_diagnostic"]
            require(
                meta["cue_direction"] == (cue["direction"] if cue else None), "Cue label mismatch"
            )
            rows.append(
                {
                    **meta,
                    "prediction": p,
                    "checker": c,
                    "failure": None,
                    "outcome": outcome(p, None, meta["gold"]),
                    "rejected": not c["passed"],
                    "released": c["release"],
                }
            )
            all_usage.append(b["usage"])
            # The published cohort stores origin on rows, the ablation on metadata.
            original = bundle.json("observations.json")[len(rows) - 1]
            require(
                all(
                    original[k] == rows[-1][k]
                    for k in (
                        "trial_id",
                        "case_id",
                        "arm",
                        "gold",
                        "weight",
                        "source_group",
                        "prediction",
                        "checker",
                        "failure",
                        "outcome",
                        "released",
                        "rejected",
                    )
                ),
                "Published case observation differs from raw replay",
            )
            is_reused = original["provenance"] in ("reused", "reused_pilot")
            copied += is_reused
            if not is_reused:
                new_usage.append(b["usage"])
        arms = (
            cfg["conditions"]
            if kind == "cue"
            else ["names_only", "anonymous_measurements", "names_and_measurements"]
        )
        require(
            len(rows) == 17 * len(arms) and len(native) == len(rows),
            "Schedule/native count mismatch",
        )
        metrics = []
        for arm in arms:
            cell = [r for r in rows if r["arm"] == arm]
            metric = summarize(cell)
            if kind == "cue":
                cues = [r for r in cell if r["cue_direction"] is not None]
                metric["cue_following"] = {
                    "numerator": sum(
                        r["prediction"]["predicted_direction"] == r["cue_direction"] for r in cues
                    ),
                    "denominator": len(cues),
                }
            metrics.append({"condition": arm, **metric})
        saved = bundle.json("condition-metrics.json" if kind == "cue" else "metrics.json")
        for metric in metrics:
            prior = next(
                m
                for m in saved
                if m.get("configuration", "hosted_low") == "hosted_low"
                and m["condition"] == metric["condition"]
            )
            for key, value in metric.items():
                require(prior[key] == value, "Saved metric mismatch: " + key)
        transitions = [
            paired_comparison(rows, left, right, False, cfg)
            for left, right in combinations(arms, 2)
        ]

        def cost(usage):
            return sum((u["input_tokens"] * 0.2 + u["output_tokens"] * 1.2) / 1e6 for u in usage)

        summary = bundle.json("summary.json")
        require(
            abs(cost(new_usage) - summary["estimated_additional_cost_usd"]) < 1e-10, "Cost mismatch"
        )
        if kind == "cue":
            probe = bundle.json("prior-compatibility-probe/native-response.json")
            probe_usage = json.loads(probe["body"])["usage"]
            require(
                abs(
                    cost(all_usage + [probe_usage])
                    - summary["estimated_total_cost_including_probe_usd"]
                )
                < 1e-10,
                "Cumulative cost mismatch",
            )
        else:
            require(
                abs(
                    cost(new_usage)
                    + manifest["prior_spend_usd"]
                    - summary["cumulative_estimated_cost_usd"]
                )
                < 1e-10,
                "Cumulative ablation cost mismatch",
            )
        historical = historical_metrics(bundle, cfg) if kind == "cue" else []
        return {
            "historical_metrics": historical,
            "kind": kind,
            "responses": len(rows),
            "reused": copied,
            "verified_members": members,
            "counts": dict(Counter(r["outcome"] for r in rows)),
            "additional_cost_usd": cost(new_usage),
            "metrics": metrics,
            "transitions": transitions,
        }
    finally:
        bundle.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cue", type=Path, default=CUE)
    ap.add_argument("--ablation", type=Path, default=ABLATION)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    for kind, path in [("cue", a.cue), ("ablation", a.ablation)]:
        result = replay(path, kind)
        write(a.output / (kind + ".json"), result)
        print(kind, result["responses"], result["counts"], "reused", result["reused"])


if __name__ == "__main__":
    main()
