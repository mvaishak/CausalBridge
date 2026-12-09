"""Score Track A trace files against an oracle, side by side (offline, no model calls).

python score_track_a.py [--enforce-check] [--check-by-wording] ORACLE.jsonl \
    LABEL=TRACES.jsonl[.gz] [LABEL=TRACES ...]

--enforce-check     withhold every released answer whose question check says "mismatch",
                    and add rows for wrong answers it stopped and correct answers it blocked.
--check-by-wording  also print the question-check outcome (pass / mismatch / unrecognized)
                    for each wording (template, reworded_1..3), per column.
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
    ("Question type read correctly", "reading_right"),
]
CHECK_ROWS = [
    ("Check stopped a wrong answer", "check_stopped_wrong"),
    ("Check blocked a correct answer", "check_blocked_correct"),
]
WORDINGS = ["template", "reworded_1", "reworded_2", "reworded_3"]
CHECK_STATUSES = ["pass", "mismatch", "unrecognized"]


def check_by_wording(traces, oracle):
    c = Counter()
    for t in traces:
        wording = oracle[t["runtime_case"]["case_id"]].get("wording")
        c[wording, (t.get("question_check") or {}).get("status")] += 1
    return c


def main(argv):
    enforce = "--enforce-check" in argv
    by_wording = "--check-by-wording" in argv
    argv = [a for a in argv if a not in ("--enforce-check", "--check-by-wording")]
    oracle = {r["case_id"]: r for r in read(argv[0])}
    cols, wording_cols = [], []
    for arg in argv[1:]:
        label, path = arg.split("=", 1)
        traces = read(path)
        cols.append((label, score(traces, oracle, enforce_check=enforce)))
        wording_cols.append((label, check_by_wording(traces, oracle)))
    head = "| | " + " | ".join(label for label, _ in cols) + " |"
    print(head)
    print("|---" * (len(cols) + 1) + "|")
    for name, key in ROWS + (CHECK_ROWS if enforce else []):
        cells = []
        for _, c in cols:
            if key is None:
                v = c["U_gave_up"] + c["U_withheld"] + c["U_error"]
                cells.append(f"{v} / {c['U']}")
            elif key.startswith("A_"):
                cells.append(f"{c[key]} / {c['A']}")
            elif key.startswith("U_"):
                cells.append(f"{c[key]} / {c['U']}")
            elif key.startswith("check_"):
                cells.append(str(c[key]))
            else:
                cells.append(f"{c[key]} / {c['n']}")
        print(f"| {name} | " + " | ".join(cells) + " |")
    print()
    for label, c in cols:
        print(f"{label}: {c['in_tok']} input / {c['out_tok']} output tokens")
    if by_wording:
        for label, w in wording_cols:
            print(f"\nQuestion check by wording: {label}\n")
            print("| Wording | " + " | ".join(s.capitalize() for s in CHECK_STATUSES) + " |")
            print("|---" + "|---:" * len(CHECK_STATUSES) + "|")
            for wording in WORDINGS:
                cells = " | ".join(str(w[wording, s]) for s in CHECK_STATUSES)
                print(f"| {wording} | {cells} |")


if __name__ == "__main__":
    main(sys.argv[1:])
