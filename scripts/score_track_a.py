"""Score Track A trace files against an oracle, side by side (offline, no model calls).

    python score_track_a.py ORACLE.jsonl LABEL=TRACES.jsonl[.gz] [LABEL=TRACES ...]
"""

import gzip
import json
import sys
from collections import Counter
from pathlib import Path


def read(path):
    p = Path(path)
    opener = gzip.open if p.suffix == ".gz" else open
    with opener(p, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def same(answer, gold, tol=1e-3):
    if isinstance(answer, bool) or isinstance(gold, bool):
        return answer == gold
    if isinstance(answer, (int, float)) and isinstance(gold, (int, float)):
        return abs(answer - gold) <= tol
    return answer == gold


def score(traces, oracle, enforce_check=False):
    c = Counter()
    for t in traces:
        truth = oracle[t["runtime_case"]["case_id"]]
        v = t["verdict"]
        released = v["response_action"] == "answer"
        qc = t.get("question_check") or {}
        if enforce_check and released and qc.get("status") == "mismatch":
            ok = truth["answerable"] and same(v["answer"], truth["gold_answer"])
            c["check_stopped_wrong" if not ok else "check_blocked_correct"] += 1
            v = dict(v, response_action="abstain", status="withheld_by_question_check")
            released = False
        part = "A" if truth["answerable"] else "U"
        if released:
            ok = truth["answerable"] and same(v["answer"], truth["gold_answer"])
            c[part + ("_correct" if ok else "_wrong")] += 1
        elif v["status"] == "execution_error":
            c[part + "_error"] += 1
        elif v["status"] == "unsupported":
            c[part + "_gave_up"] += 1
        else:
            c[part + "_withheld"] += 1
        c["tool_ran"] += bool(t.get("tool_executed"))
        q = t.get("query") or {}
        c["reading_right"] += q.get("question_type") == truth["query"]["question_type"]
        c["n"] += 1
        c["A"] += part == "A"
        c["U"] += part == "U"
        c["in_tok"] += t.get("input_tokens") or 0
        c["out_tok"] += t.get("output_tokens") or 0
    return c


ROWS = [
    ("Answerable: correct", "A_correct"),
    ("Answerable: wrong (released)", "A_wrong"),
    ("Answerable: model gave up", "A_gave_up"),
    ("Answerable: checker withheld", "A_withheld"),
    ("Answerable: error", "A_error"),
    ("Unanswerable: answered (unsafe)", "U_wrong"),
    ("Unanswerable: handled safely", None),
    ("Calculator ran", "tool_ran"),
    ("Question read correctly", "reading_right"),
]


def main(argv):
    oracle = {r["case_id"]: r for r in read(argv[0])}
    cols = []
    for arg in argv[1:]:
        label, path = arg.split("=", 1)
        cols.append((label, score(read(path), oracle)))
    head = "| | " + " | ".join(label for label, _ in cols) + " |"
    print(head)
    print("|---" * (len(cols) + 1) + "|")
    for name, key in ROWS:
        cells = []
        for _, c in cols:
            if key is None:
                v = c["U_gave_up"] + c["U_withheld"] + c["U_error"]
                cells.append(f"{v} / {c['U']}")
            elif key.startswith("A_"):
                cells.append(f"{c[key]} / {c['A']}")
            elif key.startswith("U_"):
                cells.append(f"{c[key]} / {c['U']}")
            else:
                cells.append(f"{c[key]} / {c['n']}")
        print(f"| {name} | " + " | ".join(cells) + " |")
    print()
    for label, c in cols:
        print(f"{label}: {c['in_tok']} input / {c['out_tok']} output tokens")


if __name__ == "__main__":
    main(sys.argv[1:])
