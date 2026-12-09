"""Score step 4 with the second reading enforced offline.

For each run (model, rung, repeat) and each reader, a released answer is withheld when
the reader's second reading of that question differs from the run's own reading.
"""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from score_track_a import read, same  # noqa: E402

from causalbridge.pipeline import compare_readings  # noqa: E402
from causalbridge.schemas import Query  # noqa: E402

R = Path(__file__).resolve().parents[1]
RUNS = R / "artifacts/track-a-hosted/track-a"
orc = {r["case_id"]: r for r in read(R / "data/oracle/track_a_holdout_oracle.jsonl")}
REPS = ["rep1", "rep2", "rep3"]
readings = {}
for reader in ["grok", "luna-strict"]:
    for rep in REPS:
        p = RUNS / f"second-reading/{reader}/{rep}.jsonl.gz"
        if p.exists():
            readings[reader, rep] = {r["case_id"]: r for r in read(p)}


def score(traces, reads):
    c = Counter()
    for t in traces:
        cid = t["runtime_case"]["case_id"]
        truth = orc[cid]
        v = t["verdict"]
        released = v["response_action"] == "answer"
        ok = released and truth["answerable"] and same(v["answer"], truth["gold_answer"])
        r = reads.get(cid) if reads is not None else None
        disagree = False
        if r is not None and r["query"] is not None and t.get("query") is not None:
            disagree = (
                compare_readings(
                    Query.model_validate(t["query"]), Query.model_validate(r["query"])
                ).status
                == "disagree"
            )
            c["disagree"] += disagree
        if reads is not None and r is not None and r["query"] is None:
            c["read_failed"] += 1
        if released and disagree:
            c["stopped_wrong" if not ok else "blocked_correct"] += 1
            released = ok = False
        part = "A" if truth["answerable"] else "U"
        if released:
            c[part + ("_correct" if ok else "_wrong")] += 1
        elif v["status"] == "execution_error":
            c[part + "_error"] += 1
        else:
            c[part + "_held"] += 1
    return c


print(
    "run | reader | right/90 | wrong | refused_ok/60 | crash | disagree"
    " | stopped_wrong | blocked_correct | reps"
)
for model in sys.argv[1:] or ["grok", "luna-strict", "luna"]:
    for rung in ["R0", "R2", "O2"]:
        for reader in [None, "grok", "luna-strict"]:
            cs = []
            for rep in REPS:
                p = RUNS / f"{model}/{rep}/{rung}.jsonl.gz"
                if not p.exists():
                    continue
                if reader is not None and (reader, rep) not in readings:
                    continue
                cs.append(score(read(p), None if reader is None else readings[reader, rep]))
            if not cs:
                continue
            m = lambda k, cs=cs: sum(c[k] for c in cs) / len(cs)  # noqa: E731
            print(
                f"{model} {rung} | {reader or 'none'} | {m('A_correct'):.1f} | "
                f"{m('A_wrong') + m('U_wrong'):.1f} | {m('U_held'):.1f} | "
                f"{m('A_error') + m('U_error'):.1f} | {m('disagree'):.1f} | "
                f"{m('stopped_wrong'):.1f} | {m('blocked_correct'):.1f} | {len(cs)}"
            )
