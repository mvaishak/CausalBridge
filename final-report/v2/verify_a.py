"""Rebuild Track A figures and outcome tables from a specified CausalBridge checkout."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("repository", type=Path)
parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
args = parser.parse_args()
repo = args.repository.resolve()
out = args.output
out.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(repo / "src"), str(repo / "scripts")]
from causalbridge.benchmark.holdout import write_track_a_holdout
from causalbridge.pipeline import compare_readings
from causalbridge.schemas import Query
from score_track_a import read, same, score

root = repo / "artifacts/track-a-hosted"
def index(rows):
    rows = list(rows)
    result = {r["case_id"]: r for r in rows}
    assert len(rows) == len(result)
    return result

with TemporaryDirectory() as tmp:
    public, key = Path(tmp) / "holdout/public.jsonl", Path(tmp) / "oracle/key.jsonl"
    write_track_a_holdout(public, key)
    assert public.read_bytes() == (repo / "data/holdout/track_a_holdout.jsonl").read_bytes()
    assert hashlib.sha256(key.read_bytes()).hexdigest() == "a4ca95fb73c489d037533aa721a3655e130a1cea80c8b4aef21b29cb9ef531d6"
    truth = index(read(key))

def outcomes(traces, key):
    counts = Counter()
    ids = [t["runtime_case"]["case_id"] for t in traces]
    assert len(ids) == len(key) and set(ids) == key.keys()
    for t, cid in zip(traces, ids):
        o = key[cid]
        side = "A" if o["answerable"] else "U"
        v = t["verdict"]
        reason = v["reason_code"]
        if v["response_action"] == "answer":
            correct = o["answerable"] and same(v["answer"], o["gold_answer"])
            category = "right" if correct else "wrong"
        elif v["status"] == "execution_error":
            category = "format" if reason == "structured_output_error" else "failure"
        elif reason in ("missing_evidence", "model_abstention"):
            category = "abstain"
        else:
            assert reason in ("requested_quantity_mismatch", "answer_inconsistent_with_result"), reason
            category = "hold"
        counts[side + "_" + category] += 1
    assert sum(counts.values()) == len(key)
    saved = score(traces, key)
    for part in ("A", "U"):
        assert counts[part + "_format"] + counts[part + "_failure"] == saved[part + "_error"]
        assert counts[part + "_wrong"] == saved[part + "_wrong"]
        assert counts[part + "_right"] == saved[part + "_correct"]
    return counts

totals = {}
checks = Counter()
per_run = []
keyword_runs = []
primary_right = []
wording = Counter()
for model in ("luna", "grok", "luna-strict"):
    for rung in ("R0", "R2", "O1", "O2", "D0"):
        if model == "luna" and rung == "D0":
            continue
        totals[model, rung] = combined = Counter()
        for i in (1, 2, 3):
            traces = list(read(root / f"track-a/{model}/rep{i}/{rung}.jsonl.gz"))
            counts = outcomes(traces, truth)
            combined.update(counts)
            per_run.append((model, rung, i, counts))
            if rung != "D0":
                checked = score(traces, truth, enforce_check=True)
                keyword_runs.append((model, rung, i, checked))
            if (model, rung) == ("luna", "R2"):
                primary_right.append(counts["A_right"])
            if (model,rung,i) == ("luna-strict","O1",1):
                for t in traces:
                    cid = t["runtime_case"]["case_id"]
                    wording[truth[cid]["wording"],t["question_check"]["status"]] += 1
            if (model,rung) != ("grok","R2"):
                continue
            keyword = score(traces, truth, enforce_check=True)
            checks["keyword_wrong"] += keyword["A_wrong"]
            checks["keyword_blocked"] += keyword["check_blocked_correct"]
            checks["reading_right"] += score(traces, truth)["reading_right"]
            readings = index(read(root / f"track-a/second-reading/luna-strict/rep{i}.jsonl.gz"))
            assert readings.keys() == truth.keys()
            for t in traces:
                cid = t["runtime_case"]["case_id"]
                v = t["verdict"]
                if v["response_action"] != "answer":
                    continue
                correct = truth[cid]["answerable"] and same(v["answer"],truth[cid]["gold_answer"])
                a, b = t["query"], readings[cid]["query"]
                disagree = a and b and compare_readings(Query.model_validate(a), Query.model_validate(b)).status == "disagree"
                checks["second_blocked"] += bool(disagree and correct)
                checks["second_wrong"] += bool(not disagree and not correct)

def share(c):
    wrong = c["A_wrong"] + c["U_wrong"]
    return 100 * wrong / (c["A_right"] + wrong)

def row(model, rung, label):
    c = totals[model,rung]
    r,w,u = (c[k]/3 for k in ("A_right","A_wrong","U_wrong"))
    return f"{label} & \\Abar{{{r:.4f}}}{{{w:.4f}}}{{{u:.4f}}} & {r:.1f} & {w:.1f} & {u:.1f} & {share(c):.1f}\\% \\\\"

lines = ["% Generated by verify_a.py. Counts average three repeats. Wrong share pools releases."]
for model, label in [("luna","Luna"),("grok","Grok")]:
    lines.append(r"\multicolumn{6}{l}{\textbf{" + label + r"}}\\[-1pt]")
    for rung,label in [("R2",r"R2 (primary)"),("R0","R0 (old prompt)"),("O1","O1 (oracle)")]:
        lines.append(row(model,rung,label))
    if model == "luna":
        lines.append(row("luna-strict","R2",r"R2 strict$^\dagger$"))
    lines.append(row("luna-strict" if model=="luna" else model,"D0",r"D0 alone$^\dagger$"))
    if model == "luna":
        lines.append(r"\addlinespace[2pt]")
(out/"track-a-bars.tex").write_text(r"\newcommand{\Arows}{%"+"\n"+"\n".join(lines)+"\n}\n")
wrong = [totals["grok","R2"]["A_wrong"],checks["keyword_wrong"],checks["second_wrong"]]
blocked = [0,checks["keyword_blocked"],checks["second_blocked"]]
lines = []
for color,values in [("cWrong",wrong),("cAbst",blocked)]:
    coordinates = " ".join(f"({i},{v/3:.1f})" for i,v in enumerate(values,1))
    lines.append(r"\addplot[fill=" + color + r",draw=black!60] coordinates {" + coordinates + "};")
(out/"track-a-check.tex").write_text("\n".join(lines)+"\n")

cols = ["A_right","A_wrong","A_abstain","A_hold","A_format","A_failure",
        "U_wrong","U_abstain","U_hold","U_format","U_failure"]
md = ["# Track A outcomes by repeat", "",
      "Each row contains the same 90 answerable (A) and 60 unanswerable (U) questions. "
      "Abstain covers an explicit refusal or an identified evidence gap. Hold covers a wrong operation or an answer inconsistent with the tool result. "
      "Format covers invalid structured outputs. Other failure covers the single model error. Values are counts. "
      "A hold on an unanswerable item prevents release but is not credited here as an explicit evidence-based abstention.", "",
      "|Model|Run|Repeat|"+"|".join(cols)+"|", "|"+"---|"*(len(cols)+3)]
for m,r,i,c in per_run:
    assert sum(c[k] for k in cols[:6]) == 90 and sum(c[k] for k in cols[6:]) == 60
    md.append("|"+"|".join(map(str,[m,r,i]+[c[k] for k in cols]))+"|")
md.extend(["", "## Frozen keyword-check replay", "",
           "Each original tool rung was also scored with keyword mismatches enforced. Strict Luna rows are exploratory reruns on the same questions. "
           "The last two columns count changes from the unmodified run above. Every other original outcome keeps its previous classification.", "",
           "|Model|Run|Repeat|Right released|Wrong released|Wrong stopped|Right withheld|",
           "|---|---|---:|---:|---:|---:|---:|"])
for model,rung,i,c in keyword_runs:
    values = [model,rung,i,c["A_correct"],c["A_wrong"]+c["U_wrong"],c["check_stopped_wrong"],c["check_blocked_correct"]]
    md.append("|"+"|".join(map(str,values))+"|")
(out/"track-a-outcomes.md").write_text("\n".join(md)+"\n")
pilot = index(read(repo/"artifacts/final-delivery/track-a-live/oracle.jsonl"))
for m in ("luna","grok"):
    for rung in ("R0","R2"):
        c = sum((score(read(root/f"track-a-pilot/{m}/rep{i}/{rung}.jsonl.gz"),pilot) for i in (1,2,3)),Counter())
        print("Development",m,rung,"A right/wrong per repeat",c["A_correct"]/3,c["A_wrong"]/3)
local = score(read(repo/"artifacts/final-delivery/track-a-live/traces.jsonl.gz"),pilot)
print("Pilot",local["A_correct"],local["A_wrong"],local["reading_right"],"of",local["n"])
print("Holdout primary Luna correct by repeat",primary_right)
print("Grok R2 check totals",checks)
print("Known-correct reading, keyword by wording",wording)
print("All 42 holdout repeats reconcile to 90 answerable and 60 unanswerable each.")
