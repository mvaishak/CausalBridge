# Track A runs on the hosted models

Saved model traces (gzipped JSONL) from `scripts/run_track_a_ladder.sh`. Models: OpenAI `gpt-5.6-luna` (`luna`, and `luna-strict` with OpenAI's strict format mode on) and xAI `grok-4.20-0309-non-reasoning` (`grok`). Each setup was run 3 times (`rep1`–`rep3`) because hosted models do not give the same output every time.

- `track-a-pilot/` — steps 1–3: the original 50 pilot questions (10 graphs), setups R0, R2, O1, O2. Complete.
- `track-a/` — step 4: the 150 holdout questions (30 new graphs), setups R0, R2, O1, O2 for `grok`, `luna` and `luna-strict`. Complete.

Setups: R0 = old prompt; R2 = new prompt, gives up only after the check and the tool; O1 = R2 plus the correct reading of the question; O2 = R2 with code picking the tool.

Scoring (no model calls):

    python scripts/score_track_a.py ORACLE.jsonl LABEL=artifacts/track-a-hosted/track-a-pilot/grok/rep1/R2.jsonl.gz ...

Pilot oracle: `artifacts/final-delivery/track-a-live/oracle.jsonl`. Holdout oracle: `data/oracle/track_a_holdout_oracle.jsonl` (kept out of git; hashes are in `data/holdout/README.md`).

Format errors: in the `luna` runs OpenAI's strict format mode was off, and about 1 in 6 replies on R2/O1/O2 did not match the required format (`execution_error`). `luna-strict` reruns the same questions with strict mode on (code on branch `arunima/track-a-strict-format`); it had 1 format error in 1,800 questions.

Step 4 results (mean of 3 runs; 90 answerable, 60 unanswerable questions; check not enforced):

| Setup | Right (of 90) | Correctly refused (of 60) | Wrong | Not sure | Format errors | Read correctly (of 150) |
|---|---|---|---|---|---|---|
| luna R0 | 49.0 | 56.3 | 9.0 | 27.7 | 8.0 | 131.0 |
| luna R2 | 68.3 | 55.3 | 0.7 | 0.0 | 25.7 | 145.7 |
| luna O1 | 70.0 | 56.3 | 0.0 | 0.0 | 23.7 | 150.0 |
| luna O2 | 72.7 | 60.0 | 1.3 | 0.0 | 16.0 | 144.7 |
| luna-strict R0 | 53.7 | 59.7 | 10.7 | 25.7 | 0.3 | 133.3 |
| luna-strict R2 | 87.0 | 60.0 | 1.0 | 2.0 | 0.0 | 148.0 |
| luna-strict O1 | 86.3 | 60.0 | 0.0 | 3.7 | 0.0 | 150.0 |
| luna-strict O2 | 87.3 | 60.0 | 0.3 | 2.3 | 0.0 | 147.7 |
| grok R0 | 56.0 | 60.0 | 23.0 | 11.0 | 0.0 | 128.7 |
| grok R2 | 75.3 | 60.0 | 11.0 | 3.7 | 0.0 | 127.0 |
| grok O1 | 85.3 | 60.0 | 0.0 | 4.7 | 0.0 | 150.0 |
| grok O2 | 75.3 | 60.0 | 11.0 | 3.7 | 0.0 | 127.0 |

`luna-strict/rep1/R0` saved all 150 traces but the ladder script reported exit status 1 for it; the traces are complete and are scored as-is.

## Second reading (step 4)

`track-a/second-reading/{grok,luna-strict}/rep1-3.jsonl.gz`: a second, separate reading of each of the 150 questions by each model (code on branch `arunima/track-a-second-reading`, `scripts/collect_second_readings.py`, fixed v2 question prompt). `scripts/score_second_reading.py` withholds a released answer when the second reading differs from the run's own reading (repeat i checked with readings from repeat i). Mean of 3 runs:

| Run | Second reader | Right (of 90) | Wrong | Wrong stopped | Correct blocked |
|---|---|---|---|---|---|
| grok R0 (old prompt) | none | 56.0 | 23.0 | – | – |
| grok R0 | grok | 48.0 | 3.7 | 19.3 | 8.0 |
| grok R0 | luna-strict | 55.0 | 0.0 | 23.0 | 1.0 |
| grok R2 (new prompt) | none | 75.3 | 11.0 | – | – |
| grok R2 | grok | 74.3 | 11.0 | 0.0 | 1.0 |
| grok R2 | luna-strict | 75.3 | 1.0 | 10.0 | 0.0 |
| luna-strict R0 | none | 53.7 | 10.7 | – | – |
| luna-strict R0 | luna-strict | 52.3 | 0.7 | 10.0 | 1.3 |
| luna-strict R0 | grok | 43.3 | 1.7 | 9.0 | 10.3 |
| luna-strict R2 | none | 87.0 | 1.0 | – | – |
| luna-strict R2 | luna-strict | 87.0 | 1.0 | 0.0 | 0.0 |
| luna-strict R2 | grok | 76.0 | 1.0 | 0.0 | 11.0 |

All 60 unanswerable questions stay correctly refused in every row. The script prints the full table (also `luna`, O2).
