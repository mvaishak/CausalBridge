# Track A holdout (G011–G040)

New questions for step 4 of the Track A plan, frozen on Tue Dec 8 2026 before any model saw them.

- **Built by** `src/causalbridge/benchmark/holdout.py`; regenerate with `python -m causalbridge.benchmark.holdout`.
- **Size:** 30 graph groups, 150 questions: 90 answerable, 60 unanswerable.
- **Each group** has 5 questions, the same design as the pilot:
  - the main question with only the graph shown (unanswerable);
  - the main question with every table except the outcome's (unanswerable);
  - the main question with every table (answerable);
  - a path question;
  - "does the outcome affect the cause?" (answerable: zero effect).
- **Main question type** rotates between direction, size and a single intervention probability. The pilot never asked for a single probability.
- **Wording:** every question type has its old template wording and three new rewordings. About a quarter of the questions use the template. The oracle's `wording` field says which wording each question uses, so results can be split.
- **Named variables:** groups G036–G040 use real names (Smoking/Tar/Cancer, Drug/Severity/Recovery, …) for the report's examples.
- **Fallback, fixed in advance:** if there is not enough time, report only the first 20 groups (G011–G030, 100 questions).

The answer key is written to `data/oracle/track_a_holdout_oracle.jsonl`. That path is git-ignored and is rebuilt by the same command. `tests/test_holdout.py` checks:
- every answer, recomputed exactly with fractions;
- every "can't tell" witness;
- that no answer leaks into the public file;
- that the rewordings appear in neither prompt v2 nor the question-check code.

## Freeze hashes (SHA-256)

| File | SHA-256 |
|---|---|
| `data/holdout/track_a_holdout.jsonl` | `00b617630e2e72c19aaf5e0a4a822b58d7148120087b54cb9a31860c1fd65fc4` |
| `data/oracle/track_a_holdout_oracle.jsonl` | `a4ca95fb73c489d037533aa721a3655e130a1cea80c8b4aef21b29cb9ef531d6` |

**Rule:** nobody edits these questions after any run. The plan also asks a teammate who has not read the question-check rules to review the rewordings before step 4 runs.

## Decisions fixed before the first step-4 run (Tue Dec 8 2026)

- **Main result: R2** (prompt v2, give up only after the check and the tool), on each model. It was the best setup in steps 1–3 on both models. R0, O1 and O2 run alongside it for comparison. Every rung is also reported with the question check enforced, scored offline.
- **Deviation:** no teammate reviewed the rewordings before step 4. Arunima chose to start without that review. The rewordings were written by the same assistant that built the question check, so the reworded results are less independent than planned. The report says so.
