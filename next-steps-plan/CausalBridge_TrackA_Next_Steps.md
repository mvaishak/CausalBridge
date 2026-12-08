# Track A — Next Steps (Detailed Plan)

*Deadline: report due Fri Dec 11 at end of day; we aim to finish Thu Dec 10 night. Results freeze Wed Dec 9 at 11 pm.*
*Owner: Arunima runs all of Track A end to end. Every run uses the hosted model Kris set up. Nothing runs on Qwen3-8B or DSMLP.*
*Code: branch `arunima/track-a-hosted-model`, draft PR #24 into `codex/scientific-consolidation-20261122`. It builds on Kris's hosted-model client (PR #23).*

## Why these steps

The pilot got 1 of 29 answerable questions right. It had two separate problems:

1. **Prompting and protocol** lost most of the answers.
   - The model gave up before the calculator ran on 23 of 29 questions.
   - It never chose `compute_effect`.
   - The question types were never defined for it.
2. **Misreading** produced the wrong answer that still passed every check.
   - The question was "Does changing X from 0 to 1 increase Y?"
   - The model read it as P(Y=1 | do(X=1)). The calculator correctly returned 0.312, and the checker passed it.
   - The true answer is "No, it decreases Y" (0.562 → 0.312).
   - Only the LLM ever sees the question's words. The calculator and the checker work only from the LLM's reading, so they inherit any mistake in it.
   - The reading was wrong on 41 of 50 questions.

**What the next steps must show:**

| # | Question | Answered by |
|---|---|---|
| Q1 | Does a **stronger model** read the questions better? | P0 (old pilot, old setup, new model) vs. the saved 8B pilot |
| Q2 | How much of the failure is **prompting/protocol**? | R2 vs. R0 on the new questions |
| Q3 | How much is **misreading**? | O1 vs. R2 on the new questions |
| Q4 | Does the **question check** stop misread answers on *new wording* without blocking correct ones? | Fix 3, recorded on every run |

All runs use one model, so Q2 and Q3 are measured within that model.

---

## Step 1 — Freeze the test plan · Arunima · **Tue Dec 8, before any run**

Write and commit `docs/research/final-protocol.md` on the Track A branch. Copy the Track A section of this document into it, including Q1–Q4, the run table, the metrics and the success criteria. Then record SHA-256 hashes for the new question file and its answer key.

**Fixed settings:**

| Setting | Value |
|---|---|
| Main model | `gpt-5.6-luna` (OpenAI), reasoning effort low, seed 261, up to 4,096 output tokens. Frozen in `configs/track-a-gpt-5.6-luna.json` |
| Second model (optional) | `grok-4.20-0309-non-reasoning` (xAI), temperature 0. Frozen in `configs/track-a-grok-4.20.json` |
| Repeats | Hosted models don't give identical answers twice, so every run is done **3 times**. We report the mean and range |
| Prompt v2 | frozen as in the PR; written from G001–G010 only |
| Question check | `record` mode on every run |

**Rule:** after the freeze, nothing changes (prompts, the question-check rules, the question list or the criteria). Anything unavoidable is written down as a deviation.

## Step 2 — Set up and smoke test · Arunima · Tue Dec 8

The code is already on the branch:
- prompt v2;
- the option to give up only after the tool runs;
- the oracle runs O1 and O2;
- the question check;
- the frozen model configs;
- the run script.

```bash
git checkout arunima/track-a-hosted-model
uv sync --extra anm
uv run --extra anm pytest          # 1,312 pass offline
export OPENAI_API_KEY=...          # your personal key from Kris; never commit it
uv run --extra anm causalbridge doctor --config configs/track-a-gpt-5.6-luna.json --probe
```

- **Smoke test** (practice only, not evidence): 5 pilot questions with R2. Write down the cost per question.
- **Gate:** the smoke run must finish with fewer than 10% planning or format errors.
  - If the model rejects the output format, don't change the prompt. Write it down and ask Kris about `strict_schema`.

## Step 3 — Build the new test set · Arunima · Tue Dec 8

New file: `src/causalbridge/benchmark/holdout.py`. It reuses `generator.py` and `witness.py`.

| Item | Spec |
|---|---|
| Graphs | **25 new graph groups (G011–G035)** with seeds never used before, covering the same shapes as the pilot (confounder, mediator, collider, …) |
| Questions | **About 120**, with the same mix of answerable and unanswerable questions and the same mix of what the model is shown (graph only / partial / full tables) |
| Wording | every question type in its **old template** wording **and** 2–3 **rewordings** (see below) |
| Named examples | 5 questions with real names (smoking → tar → cancer; drug / severity / recovery) for the report's examples |
| Files | `data/holdout/track_a_holdout.jsonl` (what the model sees); `data/oracle/track_a_holdout_oracle.jsonl` (answer key, kept separate) |
| Tests | `tests/test_holdout.py`: same seed gives the same file; the answer key never appears in the model's file; the answerable/unanswerable labels hold. Then run the existing leakage check |

**Rewordings must be truly new.** A teammate who hasn't read the question-check rules reviews them. Nobody edits them after any run.

| Question type | Old template | Example rewordings |
|---|---|---|
| Direction | "Does changing X from 0 to 1 increase Y?" | "If we set X to 1 instead of 0, does Y become more likely?" · "Would forcing X on raise the chance of Y?" |
| Size | "What is the effect of changing X from 0 to 1 on Y?" | "By how much does Y change if X goes from 0 to 1?" |
| One probability | (not in the pilot) | "What is the probability that Y = 1 if we set X to 1?" |
| Path | "Is there a directed path from X to Y?" | "Can X influence Y through some chain of causes?" |
| Reverse | "Does changing Y from 0 to 1 affect X?" | "If we intervene on Y, does X change?" |

## Step 4 — Diagnose the pilot offline · Arunima (+1 checker) · Tue–Wed, no model calls

Label each of the 48 pilot questions that weren't answered correctly as one of:
- **misread the question;**
- **right reading, wrong tool;**
- **gave up although the question was answerable;**
- **malformed output.**

A second person checks 10 of the labels. This gives the report the pilot's own breakdown of "prompting vs. misreading". The question-check replay is already done: it flags all 41 misreadings, stops G006 and blocks no correct answer.

## Step 5 — Run the experiments · Arunima · **Wed Dec 9**

| Run | Questions | Prompt | Gives up | Isolates | Priority |
|---|---|---|---|---|---|
| **P0** | old pilot (50) | old (v1) | at planning | the same setup as the 8B pilot, on the new model, so it measures **the model alone** | **must** |
| **R0** | new (~120) | old (v1) | at planning | the original setup on new questions | **must** |
| R1 | new | v2 | at planning | the prompt wording alone | if time |
| **R2** | new | v2 | after the tool | prompt + protocol | **must** |
| **O1** | new | correct reading given | after the tool | the cost of **misreading** | **must** |
| O2 | new | v2; code picks the tool | after the tool | reading vs. tool choice | if time |
| G2 | new | v2 | after the tool | R2 on a second model (Grok) | if time |

Every run is done 3 times (`rep1`–`rep3`) and records the question check.

```bash
for rep in rep1 rep2 rep3; do
  scripts/run_track_a_ladder.sh data/pilot/track_a_10_groups.jsonl \
    artifacts/final-delivery/track-a-live/oracle.jsonl runs/track-a-pilot/$rep R0     # = P0
  scripts/run_track_a_ladder.sh data/holdout/track_a_holdout.jsonl \
    data/oracle/track_a_holdout_oracle.jsonl runs/track-a/$rep R0 R2 O1
done
```

- **P0 vs. the 8B pilot:** the saved 8B traces are reused as they are, with no 8B rerun. Compare how often the question type was read correctly (8B: 9 of 50) and how many answers were right. The pilot is the data prompt v2 was written from, so P0 uses only the old prompt.
- **Cost estimate** (not measured yet; the smoke test checks it): `gpt-5.6-luna` costs $0.20 per million input tokens and $1.20 per million output tokens. That should come to well under $20 for everything above. The client prints soft reminders; each person's key limit is the hard cap.
- O1 reads only the correct *reading* (`case_id` + `query`) from the answer key. This is a diagnostic run and is never part of the deployable system.
- Every run writes to a new folder and saves raw responses.
- **Gate:** at **11 pm Wed**, any run that hasn't finished is left out entirely. Partial runs never go into tables.

## Step 6 — Analyse · Arunima · Wed night → Thu noon

Write `scripts/analyze_track_a_ablation.py`. It reads the run traces and, **only now**, the answer key.

**Table A** has one row per run, with these columns:
- correct answers (answerable questions);
- wrong answers;
- answers given on unanswerable questions;
- gave up;
- errors;
- calculator ran;
- reading correct.

Every row is shown twice: **without** and **with the question check enforced**. Each number is the mean over 3 repeats, with the range.

**Splits and statistics:**
- Report **old wording** and **reworded** questions separately. The reworded numbers are the evidence.
- Compare runs question by question on the same questions. Compute intervals by resampling **graph groups**, not questions.
- Add one small table for **P0 vs. the 8B pilot**: reading correct, correct answers, wrong answers.

**Answering Q1–Q4:**

| Question | Computed as |
|---|---|
| Q1 stronger model | reading correct and correct answers: P0 vs. the 8B pilot |
| Q2 prompting/protocol | correct(R2) − correct(R0) |
| Q3 misreading | correct(O1) − correct(R2) |
| Q4 question check | misread answers stopped vs. correct answers blocked, and the share of wordings it couldn't read, on reworded questions |

**Figure A:** one stacked bar per run (correct / wrong / gave up / error), in two panels: old wording and reworded.

## Step 7 — Write the Track A section · Arunima · Thu Dec 10

The section gets **about 1 page** of the 4. In order:
1. The witness example (same data, opposite effects) explains why "can't tell" is sometimes the right answer.
2. The pilot: 1 of 29, and why. Then what a stronger model does on the same 50 questions (P0).
3. The G006 walk-through in three lines, as the plain-language example.
4. Table A and Figure A.
5. The question check: what it stopped and what it blocked, on reworded questions.
6. The takeaway: *"A tool is only as reliable as the reading of the question it is given; checking an answer against the model's own reading cannot catch a misreading."*

**Writing rules:**
- No case IDs or file names in the prose.
- Write "in our sample" unless an interval excludes zero.

---

## Success, failure, inconclusive (fixed before the runs)

| | Main result (best run vs. R0, reworded questions) | Question check |
|---|---|---|
| **Success** | more correct answers, **no more wrong answers**, and ≤ 1 answer on unanswerable questions | stops misread answers, blocks ≤ 1 correct answer per 10 stopped, reads ≥ 75% of the reworded wording |
| **Failure** | more wrong answers, or > 1 answer on unanswerable questions | blocks more correct answers than that, or can't read most rewordings |
| **Inconclusive** | difference of ≤ 2 questions, the interval includes zero, or the difference is smaller than the spread across repeats | too few misread answers on reworded questions to judge |

## How we will read the outcomes

| If we see… | We write… |
|---|---|
| P0 reads far better than the 8B | "A stronger model fixes much of the misreading on its own." |
| P0 reads about as badly as the 8B | "Even a stronger model misreads these questions with the original prompt." |
| R2 ≫ R0 and O1 ≈ R2 | "Most of the original failure was the interface; once prompted well, the model reads questions correctly." |
| O1 ≫ R2 | "Even with a good prompt, the model often misreads causal questions; an independent check on the reading is needed." |
| Check works on reworded questions | "Checking the reading against the question's own words stops misread answers without hurting correct ones." |
| Check works only on the old wording | "The check works on the wording it was built from but doesn't carry over to new wording" (a limitation, reported honestly). |
| Nothing changes | A negative result: report it with the O1/O2 breakdown that shows where the failure sits. |

## Risks and fallbacks

| Risk | Fallback |
|---|---|
| `gpt-5.6-luna` fails or is rate-limited | The client retries network errors; if it still fails by Wed noon, run the must rungs on Grok (`G2`-style config) and say so |
| Key limit reached | Ask Kris to raise the limit; meanwhile finish P0, R0, R2 and O1 with fewer repeats, and report the number of repeats |
| The new test set is late | Cut to the first 15 graph groups (~70 questions), decided before any run, keeping the rewordings; never cut the rewordings |
| Runs aren't finished at the freeze | Drop them; never report partial runs |
| The section runs over 1 page | Move Figure A to the appendix (if allowed) and keep Table A |

## Not in this round (after the course)

- **Retries with corrective feedback.** These need a separately logged stage whose feedback comes only from the question's wording. Never show the correct answer or operation.
- **A "can this be answered?" oracle run.** Only worth adding if needless giving-up still dominates.
- More wordings, larger graphs, more question types, and more model families.

## Timeline

| When | Done |
|---|---|
| **Tue Dec 8** | Personal key from Kris; `doctor --probe` passes · Step 1 frozen and hashed · Step 2 smoke passed · Step 3 test set frozen · Step 4 started |
| **Wed Dec 9** | Step 5 runs · **11 pm results freeze** |
| **Thu Dec 10** | Step 6 tables by noon · Step 7 section in the full draft by 6 pm · **done by night** |
| **Fri Dec 11** | Buffer; submit |
