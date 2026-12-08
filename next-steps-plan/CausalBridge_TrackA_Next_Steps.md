# Track A — Next Steps (Detailed Plan)

*Deadline: report due Fri Dec 11 at end of day; we aim to finish Thu Dec 10 night. Results freeze Wed Dec 9 at 11 pm.*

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
| Q1 | How much of the failure is **prompting/protocol**? | R2 vs. R0 (and R1) |
| Q2 | How much is **misreading**? | O1 vs. R2 |
| Q3 | Does a **stronger model** read questions better? | R4 vs. R2 (and vs. O1) |
| Q4 | Does the **question check** stop misread answers on *new wording* without blocking correct ones? | Fix 3, recorded on every run |

---

## Step 1 — Freeze the test plan · Arunima (all sign off) · **Tue Dec 8, before any run**

Write and commit `docs/research/final-protocol.md`. Copy the Track A section of this document into it, including Q1–Q4, the run table, the metrics and the success criteria. Then record SHA-256 hashes for the new question file and its answer key.

**Fixed settings:**

| Setting | Value |
|---|---|
| 8B | `qwen3:8b`, digest `500a1f06…`, temperature 0, seed 261, 8192 in / 1024 out |
| Claude | `claude-sonnet-5-5`, thinking off. It accepts no temperature or seed, so it runs **3 times**; report the mean and range |
| Prompt v2 | frozen as in the patch; tuned on G001–G010 only |
| Question check | `record` mode on every run |

**Rule:** after the freeze, nothing changes (prompts, the question-check rules, the question list or the criteria). Anything unavoidable is written down as a deviation.

## Step 2 — Apply the code update · Vaishak · Tue Dec 8

The patch adds:
- prompt v2;
- the option to give up only after the tool runs;
- the oracle runs O1 and O2;
- the question check;
- the Claude client;
- the run script.

```bash
git checkout -b final-report-runs codex/scientific-consolidation-20261122
git apply next-steps-plan/Track_A_v2_code.patch
uv sync --extra anm --extra claude
uv run pytest
uv run ruff check src tests scripts
ant auth login      # or export ANTHROPIC_API_KEY in the shell; never commit it
```

- All 1,302 tests should pass.
- **Smoke test** on the old questions (practice data, not evidence): 5 questions with R2 on the 8B, and 5 with R4 on Claude. Write down the cost per question.
- **Gate:** the smoke runs must finish with fewer than 10% planning or format errors.
  - If Claude rejects the output format, set `"structured_output": "none"`; our own schema check still runs.

## Step 3 — Build the new test set · Arunima · Tue Dec 8

New file: `src/causalbridge/benchmark/holdout.py`. It reuses `generator.py` and `witness.py`.

| Item | Spec |
|---|---|
| Graphs | **20 new graph groups (G011–G030)** with seeds never used before, covering the same shapes as the pilot (confounder, mediator, collider, …) |
| Questions | **About 100**, with the same mix of answerable and unanswerable questions and the same mix of what the model is shown (graph only / partial / full tables) |
| Wording | every question type in its **old template** wording **and** 2–3 **rewordings** (see below) |
| Named examples | 5 questions with real names (smoking → tar → cancer; drug / severity / recovery) for the report's examples |
| Files | `data/holdout/track_a_holdout.jsonl` (what the model sees); `data/oracle/track_a_holdout_oracle.jsonl` (answer key, kept separate) |
| Tests | `tests/test_holdout.py`: same seed gives the same file; the answer key never appears in the model's file; the answerable/unanswerable labels hold. Then run the existing leakage check |

**Rewordings must be truly new.** A teammate who hasn't read the question-check rules writes or reviews them. Nobody edits them after any run.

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

## Step 5 — Run the experiments · Vaishak · **Wed Dec 9**

| Run | Prompt | Gives up | Model | Isolates | Priority |
|---|---|---|---|---|---|
| **R0** | old (v1) | at planning | 8B | the original setup on new questions | **must** |
| R1 | v2 | at planning | 8B | the prompt wording alone | if time |
| **R2** | v2 | after the tool | 8B | prompt + protocol | **must** |
| R3 | v2 | after the tool | 8B, thinking on | reasoning | if time |
| **R4** | v2 | after the tool | **Claude Sonnet 5.5** | a stronger model (**×3 repeats**) | **must** |
| R5 | v2 | after the tool | Claude, thinking on | the best configuration | if time |
| **O1** | correct reading given | after the tool | 8B | the cost of **misreading** | **must** |
| O2 | v2; code picks the tool | after the tool | 8B | reading vs. tool choice | if time |

```bash
scripts/run_track_a_ladder.sh data/holdout/track_a_holdout.jsonl \
  data/oracle/track_a_holdout_oracle.jsonl runs/track-a R0 R2 O1 R4
scripts/run_track_a_ladder.sh data/holdout/track_a_holdout.jsonl \
  data/oracle/track_a_holdout_oracle.jsonl runs/track-a-rep2 R4
scripts/run_track_a_ladder.sh data/holdout/track_a_holdout.jsonl \
  data/oracle/track_a_holdout_oracle.jsonl runs/track-a-rep3 R4
```

- **Order:** start R4 on Claude in the morning. Run R0, R2 and O1 on DSMLP at the same time. Run the "if time" rungs only after all the musts finish.
- **Cost:**
  - 8B: about 20 min per run on DSMLP (small GPU class).
  - Claude: about 300 calls per run, about $4–6 per repeat, so about $15 for R4 × 3. Set a spending cap.
- O1 reads only the correct *reading* (`case_id` + `query`) from the answer key. This is a diagnostic run and is never part of the deployable system.
- Every run writes to a new folder, saves raw responses, and records the question check.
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

Every row is shown twice: **without** and **with the question check enforced**.

**Splits and statistics:**
- Report **old wording** and **reworded** questions separately. The reworded numbers are the evidence.
- Compare runs question by question on the same questions. Compute intervals by resampling **graph groups**, not questions.
- For Claude, report the mean and range over the 3 repeats.

**Answering Q1–Q4:**

| Question | Computed as |
|---|---|
| Q1 prompting/protocol | correct(R2) − correct(R0) |
| Q2 misreading | correct(O1) − correct(R2) |
| Q3 stronger model | correct(R4) − correct(R2); how far R4 is from O1 |
| Q4 question check | misread answers stopped vs. correct answers blocked, and the share of wordings it couldn't read, on reworded questions |

**Figure A:** one stacked bar per run (correct / wrong / gave up / error), in two panels: old wording and reworded.

## Step 7 — Write the Track A section · Arunima (+Vaishak for methods) · Thu Dec 10

The section gets **about 1 page** of the 4. In order:
1. The witness example (same data, opposite effects) explains why "can't tell" is sometimes the right answer.
2. The pilot: 1 of 29, and why.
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
| **Inconclusive** | difference of ≤ 2 questions, or the interval includes zero | too few misread answers on reworded questions to judge |

## How we will read the outcomes

| If we see… | We write… |
|---|---|
| R2 ≫ R0 and O1 ≈ R2 | "Most of the original failure was the interface; once prompted well, the model reads questions correctly." |
| O1 ≫ R2 | "Even with a good prompt, the model often misreads causal questions; an independent check on the reading is needed." |
| R4 ≈ O1 | "A stronger model largely fixes the misreading." |
| R4 ≪ O1 | "Even a stronger model misreads questions." |
| Check works on reworded questions | "Checking the reading against the question's own words stops misread answers without hurting correct ones." |
| Check works only on the old wording | "The check works on the wording it was built from but doesn't carry over to new wording" (a limitation, reported honestly). |
| Nothing changes | A negative result: report it with the O1/O2 breakdown that shows where the failure sits. |

## Risks and fallbacks

| Risk | Fallback |
|---|---|
| Claude fails or is rate-limited | The SDK retries; switch to `structured_output: none`; if it still fails by Wed noon, use R3 (8B thinking) as the "stronger reasoning" run and say so |
| DSMLP unavailable | Run R0/R2/O1 on Claude instead, so prompting vs. misreading is measured within one model; state that the 8B comparison is missing |
| The new test set is late | Cut to 10 graph groups (~50 questions), keeping the rewordings; never cut the rewordings |
| Runs aren't finished at the freeze | Drop them; never report partial runs |
| The section runs over 1 page | Move Figure A to the appendix (if allowed) and keep Table A |

## Not in this round (after the course)

- **Retries with corrective feedback.** These need a separately logged stage whose feedback comes only from the question's wording. Never show the correct answer or operation.
- **A "can this be answered?" oracle run.** Only worth adding if needless giving-up still dominates.
- More wordings, larger graphs, more question types, and a second model family.

## Timeline

| When | Done |
|---|---|
| **Tue Dec 8, noon** | Decided: whose Claude account; DSMLP booked |
| **Tue Dec 8, night** | Step 1 frozen and hashed · Step 2 smoke passed · Step 3 test set frozen · Step 4 started |
| **Wed Dec 9** | Step 5 runs · **11 pm results freeze** |
| **Thu Dec 10** | Step 6 tables by noon · Step 7 section in the full draft by 6 pm · **done by night** |
| **Fri Dec 11** | Buffer; submit |
