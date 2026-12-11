"""Recount saved pair-level outputs and regenerate the Track B display blocks."""
import argparse
import csv
import io
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("repository", type=Path, help="Exact main checkout or export")
parser.add_argument("--write", action="store_true", help="Update results-b.tex in place")
args = parser.parse_args()
data = args.repository / "artifacts"


def rows_in(archive, member):
    source = archive.extractfile(member)
    return list(csv.DictReader(io.TextIOWrapper(source, encoding="utf8")))


def observations(directory, member):
    with tarfile.open(data / directory / "run-records.tar.gz") as archive:
        return json.load(archive.extractfile(member))


def outcome(record):
    if record["failure"] == "True":
        return "F"
    if not record["direction"]:
        return "U"
    return "C" if record["direction"] == record["reference"] else "W"


def display(counts, keys):
    return "/".join(str(counts[key]) for key in keys)


tex_path = Path(__file__).with_name("results-b.tex")
source = tex_path.read_text()
updated = source


def block(name, lines):
    global updated
    start = "% BEGIN " + name + "\n"
    end = "% END " + name
    before, body = updated.split(start)
    _, after = body.split(end)
    updated = before + start + "\n".join(lines) + "\n" + end + after


cue_sources = [
    ("hosted-evidence-ablation-20261208-140226", "observations.json",
     "hosted-cue-cohort-20261208-135324", "observations.json"),
    *((name, "ablation/observations.json", name, "cue/observations.json")
      for name in ("grok-replication-20261208-01", "grok-reasoning-replication-20261208-01")),
]
cues = defaultdict(list)
for evidence_dir, evidence_file, cue_dir, cue_file in cue_sources:
    records = observations(evidence_dir, evidence_file) + observations(cue_dir, cue_file)
    for arm in ("names_only", "anonymous_measurements", "names_and_measurements", "wrong_plain"):
        cases = [r for r in records if r["arm"] == arm]
        assert len(cases) == len({r["case_id"] for r in cases}) == 17
        assert len({r["source_group"] for r in cases}) == 7
        counts = Counter()
        for r in cases:
            assert not r["failure"]
            arrow = r["prediction"]["predicted_direction"]
            counts["U" if arrow is None else "C" if arrow == r["gold"] else "W"] += 1
        cues[arm].append(display(counts, "CWU"))
row_end = r" \\"
block("cue rows", [
    " & ".join([label, *cues[arm]]) + row_end for arm, label in (
        ("names_only", "Names only"), ("anonymous_measurements", "Numbers only"),
        ("names_and_measurements", "Names + numbers"), ("wrong_plain", "+ false hint"),
    )
])

with tarfile.open(data / "track-b-publication-20261209-01/run-records.tar.gz") as archive:
    prefix = "artifacts/controlled-gpt-baselines-20261209-01/"
    roster = json.load(archive.extractfile(prefix + "roster.json"))
    labels = {r["case_id"]: r for r in json.load(archive.extractfile(prefix + "evaluator.json"))}
    route = rows_in(archive, "artifacts/cached-reliability-routing-20261209-01/case-results.csv")
    checks = rows_in(archive, "artifacts/checker-gpt-replay-20261209-01/results/case-results.csv")

ids = {r["case_id"] for r in roster}
assert len(roster) == len(ids) == 98 and set(labels) == ids
assert {r["name"] for r in roster if not r["scored"]} == {"chambers-C12", "chambers-C13"}
for suite in {r["suite"] for r in roster}:
    manifest = args.repository / "data" / suite / "runtime/manifest.json"
    original = {r["name"] for r in json.loads(manifest.read_text())["cases"]}
    selected = {r["name"] for r in roster if r["suite"] == suite}
    assert selected <= original
    deferred = {f"S{n:03}-d{i}" for n in (9, 14, 16) for i in range(1, 6)}
    assert original - selected == (deferred if suite == "controlled-mechanisms-v1" else set())

counts = defaultdict(Counter)
seen = defaultdict(set)
def count(condition, case_id, state):
    assert case_id not in seen[condition]
    seen[condition].add(case_id)
    label = labels[case_id]
    category = label["stratum"] if label["scored"] else "chambers_stress"
    counts[condition, category][state] += 1

by_case = {}
for r in route:
    arm, case = r["condition"], r["case_id"]
    assert r["reference"] == (labels[case]["reference"] or "")
    if arm == "screened_ANM":
        continue
    by_case[arm, case] = r
    count(arm, case, outcome(r))
for r in checks:
    arm = "E4" if r["configuration"] == "raw_E4" else "cached_policy"
    original = by_case[arm, r["case_id"]]
    assert original["direction"] == r["before_direction"]
    withheld = r["incremental_suppression"] == "True"
    if withheld:
        assert outcome(original) == "C" and original["name"] == "S010-d5"
    else:
        assert r["after_direction"] == r["before_direction"]
    count(arm + "_checked", r["case_id"], "H" if withheld else outcome(original))

assert all(cases == ids for cases in seen.values())
assert Counter(r["source_arm"] for r in route if r["condition"] == "cached_policy") == {"E3":19,"E4":79}
released = [r for (arm, case), r in by_case.items()
            if arm == "E4" and r["scored"] == "True" and outcome(r) in {"C", "W"}]
assert len(released) == 56 and all(r["direction"] == labels[r["case_id"]]["anm_direction"] for r in released)
assert sum(outcome(by_case["E3", c]) == "C" and outcome(by_case["E4", c]) == "U"
           and not labels[c]["anm_direction"] for c in ids if labels[c]["stratum"] == "chambers_direction") == 6

pilot = json.loads((data / "final-delivery/track-b-diagnostics/checker-audit.json").read_text())
blocked = [r for r in pilot if r["upstream_prediction"] and not r["release"]]
assert len(blocked) == 5 and sum(r["upstream_prediction"] == r["ground_truth"] for r in blocked) == 2
arrows = [r for r in pilot if r["package"] == "E4" and r["release"]]
assert len(arrows) == 14 and sum(r["final_prediction"] != r["ground_truth"] for r in arrows) == 8

roster_rows = []
arms = [("ANM", "ANM"), ("E3", "Luna E3"), ("E4", "Luna E4"), ("E4_checked", "E4 + check"),
        ("cached_policy", "Screened"), ("cached_policy_checked", "Screen + check")]
for arm, label in arms:
    fields = [label]
    for category, n in (("synthetic_direction", 40), ("chambers_direction", 11),
                        ("sachs", 14), ("synthetic_abstention_control", 30)):
        cell = counts[arm, category]
        keys = "WUF" if category == "synthetic_abstention_control" else "CWUHF"
        assert sum(cell[k] for k in keys) == n
        fields.append(display(cell, keys))
    assert counts[arm, "chambers_abstention_control"] == {"U": 1}
    assert sum(counts[arm, "chambers_stress"].values()) == 2
    roster_rows.append(" & ".join(fields) + row_end)
block("roster rows", roster_rows)

bars = []
plot_arms = ["cached_policy_checked", "cached_policy", "E4", "E3", "ANM"]
for state, style in (("C", "fill=cRight"), ("W", "fill=cWrong"), ("U", "fill=cAbst"), ("H", "fill=white")):
    coordinates = " ".join(f"({counts[arm, 'synthetic_direction'][state]},{i})"
                           for i, arm in enumerate(plot_arms, start=1))
    bars.append(r"\addplot[" + style + ",draw=black!70,line width=0.25pt] coordinates {" + coordinates + "};")
block("synthetic bars", bars)

if args.write:
    tex_path.write_text(updated)
elif updated != source:
    raise SystemExit("Saved Track B displays differ from case records. Run with --write to regenerate.")
print("Verified 17 paired cue cases, 98 scheduled cases per condition, both checker replays, and Track B displays.")
