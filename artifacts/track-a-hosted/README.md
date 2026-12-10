# Track A runs on the hosted models

Saved model traces (gzipped JSONL) from `scripts/run_track_a_ladder.sh`. Models: OpenAI `gpt-5.6-luna` (`luna`, and `luna-strict` with OpenAI's strict format mode on) and xAI `grok-4.20-0309-non-reasoning` (`grok`). Each setup was run 3 times (`rep1`–`rep3`) because hosted models do not give the same output every time.

- `track-a-pilot/` — steps 1–3: the original 50 pilot questions (10 graphs), setups R0, R2, O1, O2. Complete.
- `track-a/` — step 4: the 150 holdout questions (30 new graphs), setups R0, R2, O1, O2 for `grok`, `luna` and `luna-strict`. Complete.

Setups: R0 = old prompt; R2 = new prompt, gives up only after the check and the tool; O1 = R2 plus the correct reading of the question; O2 = R2 with code picking the tool. D0 = model alone: no tool and no code evidence check (exploratory, see below).

Scoring (no model calls):

    python scripts/score_track_a.py [--enforce-check] [--check-by-wording] ORACLE.jsonl \
        LABEL=artifacts/track-a-hosted/track-a/grok/rep1/R2.jsonl.gz ...
    python scripts/score_second_reading.py

Pilot oracle: `artifacts/final-delivery/track-a-live/oracle.jsonl`. Holdout oracle: `data/oracle/track_a_holdout_oracle.jsonl`. It is kept out of git: rebuild it with `python -m causalbridge.benchmark.holdout` and compare against the hashes in `data/holdout/README.md`.

## Added after the freeze

The step-4 decisions were recorded at 14:15 on Dec 8 (`data/holdout/README.md`). **The frozen main result is `luna` R2: 68.3/90 right, 0.7 wrong, 25.7 format errors.** Three things were added after that. The first two came once the `luna` step-4 results were in:

- **`luna-strict`** (config at 15:11): a rerun of the same frozen questions with OpenAI's strict format mode on. Strict mode fixes response formatting, not answers. Its R2 result (87/90 right) is a rerun with the format fix, not the frozen main result.
- **The second reading** (18:34–18:52): enforcing it offline, with `luna-strict` reading for Grok, is an exploratory comparison. The reader was chosen after seeing the readings.
- **D0, model alone** (Dec 9): an extra setup to show how much of the result comes from the tools. See "Model alone (D0)" below.

None of the 60 unanswerable questions is ever answered in any setup that uses the tools. Only `grok` D0 (model alone, below) answers some. Where "Correctly refused" is below 60 (`luna` R0, R2 and O1, and `luna-strict` R0), the rest ended in a format error rather than a refusal.

Format errors: in the `luna` runs OpenAI's strict format mode was off, and about 1 in 6 replies on R2/O1/O2 did not match the required format (`execution_error`). `luna-strict` reruns the same questions with strict mode on (code in #24); it had 1 format error in 1,800 questions.

Step 4 results (mean of 3 runs; 90 answerable, 60 unanswerable questions; check not enforced):

| Setup | Right (of 90) | Correctly refused (of 60) | Wrong | Not sure | Format errors | Question type read correctly (of 150) |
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

"Question type read correctly" compares only the question type with the oracle's reading. It does not check cause and outcome.

`grok` O2 equals `grok` R2 because Grok's own plans already matched the fixed tool table on 150/150 questions. The O2 traces have `tool_selection: canonical`, so they are real O2 runs.

`luna-strict/rep1/R0` saved all 150 traces but the ladder script reported exit status 1 for it; the traces are complete and are scored as-is.

## Second reading (step 4)

`track-a/second-reading/{grok,luna-strict}/rep1-3.jsonl.gz`: a second, separate reading of each of the 150 questions by each model (code in #24, `scripts/collect_second_readings.py`, fixed v2 question prompt). `scripts/score_second_reading.py` withholds a released answer when the second reading differs from the run's own reading (repeat i checked with readings from repeat i). Mean of 3 runs:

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

No unanswerable question is answered in any row; the `luna-strict` R0 rows refuse 59.7 of 60, with the rest ending in a format error. The script prints the full table (also `luna`, O2).

## Question check enforced (step 4)

The frozen decisions say every rung is also reported with the question check enforced, scored offline. Enforcing it withholds every released answer whose check says "mismatch" (`score_track_a.py --enforce-check`). Mean of 3 runs:

| Setup | Right (of 90) | Wrong | Wrong stopped | Correct blocked |
|---|---:|---:|---:|---:|
| luna R0 | 49.0 → 41.3 | 9.0 → 6.3 | 2.7 | 7.7 |
| luna R2 | 68.3 → 58.7 | 0.7 → 0.0 | 0.7 | 9.7 |
| luna O1 | 70.0 → 59.0 | 0.0 → 0.0 | 0.0 | 11.0 |
| luna O2 | 72.7 → 62.3 | 1.3 → 0.0 | 1.3 | 10.3 |
| luna-strict R0 | 53.7 → 45.3 | 10.7 → 8.7 | 2.0 | 8.3 |
| luna-strict R2 | 87.0 → 76.0 | 1.0 → 0.0 | 1.0 | 11.0 |
| luna-strict O1 | 86.3 → 75.7 | 0.0 → 0.0 | 0.0 | 10.7 |
| luna-strict O2 | 87.3 → 76.7 | 0.3 → 0.0 | 0.3 | 10.7 |
| grok R0 | 56.0 → 45.0 | 23.0 → 19.3 | 3.7 | 11.0 |
| grok R2 | 75.3 → 66.3 | 11.0 → 7.0 | 4.0 | 9.0 |
| grok O1 | 85.3 → 76.0 | 0.0 → 0.0 | 0.0 | 9.3 |
| grok O2 | 75.3 → 66.3 | 11.0 → 7.0 | 4.0 | 9.0 |

O1 gives the model the correct reading, so every block on O1 is a false alarm by the check. The check outcome on `luna-strict` O1 rep1, by wording (`score_track_a.py --check-by-wording`):

| Wording | Pass | Mismatch | Unrecognized |
|---|---:|---:|---:|
| template | 38 | 0 | 0 |
| reworded_1 | 12 | 18 | 7 |
| reworded_2 | 22 | 0 | 15 |
| reworded_3 | 11 | 0 | 27 |

Two of the false alarms:
- "If we set X to 1 instead of 0, does Y become more likely?" is read as a probability question.
- "Can X influence Y through some chain of causes?" is read as a direction question.

**The keyword check works on the template wording and does not carry over to new wording.** That is the known limit in `src/causalbridge/verifier/question_form.py`, now measured. The check stays in record mode. The second reading (above) is the check that holds up on reworded questions.

## Model alone (D0, exploratory)

Every other setup uses the calculator, so they cannot show how much of the result comes from the tools. D0 runs the same 150 frozen questions with no tool and no code evidence check (`--answer-mode direct`):
- one model call sees the question, graph, assumptions and visible tables;
- it uses the same question-type definitions as prompt v2 and may write out its working first;
- it answers by itself or abstains by itself;
- answers are released with verdict status `unchecked`.

This was added on Dec 9, after the step-4 freeze, and is exploratory. It was run on `luna-strict` and `grok`, 3 runs each. Scored with `score_track_a.py`; mean of 3 runs:

| Setup | Right (of 90) | Wrong (answerable) | Unanswerable answered (of 60) | Format errors | Wrong share of released answers |
|---|---:|---:|---:|---:|---:|
| luna-strict R2 (with tools) | 87.0 | 1.0 | 0.0 | 0.0 | 1.1% |
| luna-strict D0 (model alone) | 88.3 | 0.7 | 0.0 | 0.7 | 0.8% |
| grok R2 (with tools) | 75.3 | 11.0 | 0.0 | 0.0 | 12.7% |
| grok D0 (model alone) | 80.0 | 10.0 | 19.0 | 0.0 | 26.6% |

By question type, D0 mean of 3 runs (right / wrong):

| Question type | Questions | luna-strict D0 | grok D0 |
|---|---:|---|---|
| reachability | 30 | 29.3 / 0.0 | 30.0 / 0.0 |
| effect_direction | 45 | 44.7 / 0.3 | 41.7 / 3.3 |
| effect_magnitude | 8 | 8.0 / 0.0 | 4.3 / 3.7 |
| intervention_probability | 7 | 6.3 / 0.3 | 4.0 / 3.0 |
| unanswerable effect_direction (should refuse) | 30 | 0 answered | 19.0 answered |
| unanswerable magnitude / probability (should refuse) | 30 | 0 answered | 0 answered |

What this shows, on these small graphs:
- **`luna-strict` does as well alone as with the tools.** It refuses all 60 unanswerable questions by itself and works the probabilities out correctly. On this holdout, the tools add no accuracy for this model.
- **For `grok`, the code evidence check is what keeps it safe.**
  - Alone, Grok answers 19 of the 60 unanswerable questions. All are direction questions where the tables are missing (34 of the 57 answers over 3 runs) or incomplete (23).
  - It answers "positive" every time, reasoning that nothing says the effect is negative.
  - It also gets about 7 of the 15 numeric questions wrong. Per run, 1.7 of these are within 0.01, but the tolerance is 0.001.
- **Grok's misreadings come from the R2 parse step.** Grok reads the question type right 150/150 alone, against 127 in R2. In D0 it sees the tables when it reads the question, while the R2 parse step sees only the question and the graph.

Limits:
- The holdout graphs have 3–4 binary variables, so the arithmetic is short. The tools may matter more on larger graphs.
- `luna-strict` is a reasoning model (`reasoning_effort: low`); `grok` is not.
- The two `luna-strict` format errors are one invalid query (`from_value` equal to `to_value`) and one reply that hit the output limit.
