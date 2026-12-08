"""Replay the Fix 3 question check on saved Track A traces (offline, no model calls).

    python scripts/replay_question_check.py TRACES.jsonl[.gz] ORACLE.jsonl OUTPUT.json

For each saved run it re-reads the original question and the model's saved parse, and
reports what the check would have done. The oracle file is used only afterwards, to
score the outcome; the check itself never sees it.
"""

import argparse
import gzip
import json
from collections import Counter
from pathlib import Path

from causalbridge.schemas import Query, RuntimeCase
from causalbridge.verifier.question_form import check_question


def read_lines(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("traces", type=Path)
    parser.add_argument("oracle", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error(f"{args.output} exists; choose a new path")
    oracle = {row["case_id"]: row for row in read_lines(args.oracle)}
    rows = []
    for trace in read_lines(args.traces):
        case = RuntimeCase.model_validate(trace["runtime_case"])
        verdict = trace["verdict"]
        released = verdict["response_action"] == "answer"
        truth = oracle[case.case_id]
        if trace.get("query") is None:
            check = None
        else:
            check = check_question(case, Query.model_validate(trace["query"]))
        blocked = check is not None and check.status == "mismatch"
        correct = released and truth["answerable"] and verdict["answer"] == truth["gold_answer"]
        rows.append(
            dict(
                case_id=case.case_id,
                question=case.question,
                answerable=truth["answerable"],
                parsed_type=(trace.get("query") or {}).get("question_type"),
                expected_type=truth["query"]["question_type"],
                check_status=None if check is None else check.status,
                check_reason=None if check is None else check.reason_code,
                original_outcome=(
                    "correct_release" if correct else "wrong_release" if released else "no_release"
                ),
                outcome_with_check="no_release" if blocked and released else None,
            )
        )
        if rows[-1]["outcome_with_check"] is None:
            rows[-1]["outcome_with_check"] = rows[-1]["original_outcome"]
    summary = dict(
        cases=len(rows),
        check=Counter(str(r["check_reason"]) for r in rows),
        parse_flagged=sum(r["check_status"] == "mismatch" for r in rows),
        parse_wrong_by_oracle=sum(
            r["parsed_type"] is not None and r["parsed_type"] != r["expected_type"] for r in rows
        ),
        original=Counter(r["original_outcome"] for r in rows),
        with_check=Counter(r["outcome_with_check"] for r in rows),
        wrong_releases_stopped=[
            r["case_id"]
            for r in rows
            if r["original_outcome"] == "wrong_release"
            and r["outcome_with_check"] != r["original_outcome"]
        ],
        correct_releases_lost=[
            r["case_id"]
            for r in rows
            if r["original_outcome"] == "correct_release"
            and r["outcome_with_check"] != r["original_outcome"]
        ],
    )
    args.output.write_text(json.dumps(dict(summary=summary, cases=rows), indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
