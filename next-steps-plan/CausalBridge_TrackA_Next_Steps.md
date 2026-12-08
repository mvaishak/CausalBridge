# Track A — Next Steps (Detailed Plan)

*Deadline: report due Fri Dec 11 at end of day; we aim to finish Thu Dec 10 night. Results freeze Wed Dec 9 at 11 pm.*
*Owner: Arunima runs all of Track A end to end on the two hosted models Kris set up: `gpt-5.6-luna` (OpenAI) and `grok-4.20-0309-non-reasoning` (xAI). Nothing runs on Qwen3-8B or DSMLP; the 8B numbers are the saved pilot results.*
*Code: branch `arunima/track-a-hosted-model`, draft PR #24 into `codex/scientific-consolidation-20261122`. It builds on Kris's hosted-model client (PR #23).*

## TL;DR — four steps, each building on the last

| Step | Questions | What we run (on both models) | What it tells us |
|---|---|---|---|
| **1. Same test, new models** | pilot 50 | The pilot exactly as it was (R0) | Three columns, **8B / OpenAI / Grok**: is a stronger model better on its own? |
| **2. Better prompting** | pilot 50 | New prompt + give up only after the calculator runs (R2) | How much of the failure was **our prompt** |
| **3. Misreading vs. wrong tool** | pilot 50 | The correct reading is handed over (O1); code picks the tool (O2); the question check on every run | Which failures are **"read it wrong"** and which are **"read it right, picked the wrong tool"** |
| **4. Bigger, new test** | **~150 new** (30 graphs) | All of the above on new questions, including reworded ones | **Does the fix hold up on questions nobody has seen?** |

**Honest caveat:** prompt v2 and the question check were written by looking at the 50 pilot questions. So steps 2–3 will probably look good on them, and on their own they don't prove much. Steps 1–3 show **where** the problem is; step 4 is the real test of the fix.

## Why these steps

The pilot (Qwen3-8B) got 1 of 29 answerable questions right. It had two separate problems:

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

| # | Question | Answered by |
|---|---|---|
| Q1 | Is a **stronger model** better on its own? | Step 1: R0 on OpenAI and Grok vs. the saved 8B |
| Q2 | How much of the failure is **prompting**? | Step 2: R2 − R0, per model |
| Q3 | How much is **misreading**, and how much is **the wrong tool**? | Step 3: O1 − R2 (misreading) and O2 − R2 (tool choice), per model |
| Q4 | Do the fixes hold on **new questions and new wording**? | Step 4: the same rungs on the new set; the question check on reworded questions |

---

## Step 0 — Set up and freeze · Arunima · **Tue Dec 8, before any run**

1. Get personal OpenAI and xAI keys from Kris. Keep them in the shell only (`OPENAI_API_KEY`, `XAI_API_KEY`); never commit them.
2. Check both:
   ```bash
   git checkout arunima/track-a-hosted-model
   uv sync --extra anm && uv run --extra anm pytest          # 1,312 pass offline
   uv run --extra anm causalbridge doctor --config configs/track-a-gpt-5.6-luna.json --probe
   uv run --extra anm causalbridge doctor --config configs/track-a-grok-4.20.json --probe
   ```
3. Write and commit `docs/research/final-protocol.md` with this plan's Q1–Q4, runs, metrics and success criteria.

**Fixed settings:**

| Setting | Value |
|---|---|
| OpenAI | `gpt-5.6-luna`, reasoning effort low, seed 261, up to 4,096 output tokens (`configs/track-a-gpt-5.6-luna.json`) |
| Grok | `grok-4.20-0309-non-reasoning`, temperature 0, seed 261 (`configs/track-a-grok-4.20.json`) |
| 8B | the saved pilot traces only; no rerun |
| Repeats | hosted models don't give identical answers twice, so every run is done **3 times**; report the mean and range |
| Prompt v2 | frozen as in the PR |
| Question check | `record` mode on every run; "with the check" is computed offline |

**Rule:** after the freeze, nothing changes (prompts, the question-check rules, the question list or the criteria). Anything unavoidable is written down as a deviation.

## Steps 1–3 — The pilot 50 on both models · Arunima · **Tue Dec 8 night – Wed Dec 9 morning**

These need no new data, so they can start as soon as the keys work.

| Rung | Prompt | Gives up | Step | Isolates |
|---|---|---|---|---|
| **R0** | old (v1) | at planning | 1 | the **model** alone (same setup as the 8B pilot) |
| R1 | v2 | at planning | (extra) | the prompt wording alone |
| **R2** | v2 | after the tool | 2 | **prompting** + protocol |
| **O1** | correct reading given | after the tool | 3 | the cost of **misreading** |
| **O2** | v2; code picks the tool | after the tool | 3 | the cost of **picking the wrong tool** |

```bash
P=data/pilot/track_a_10_groups.jsonl
K=artifacts/final-delivery/track-a-live/oracle.jsonl      # O1 reads only case_id + query
for m in luna grok; do for rep in rep1 rep2 rep3; do
  scripts/run_track_a_ladder.sh $m $P $K runs/track-a-pilot/$m/$rep     # R0 R2 O1 O2
done; done
```

- **First run is the smoke test:** after `luna/rep1` R0 finishes, check the cost and the error rate. **Gate:** fewer than 20% planning or format errors. If a model rejects the output format, don't change the prompt; write it down and ask Kris about `strict_schema`. **Deviation (Tue Dec 8, decided by Arunima after the step-2 runs):** the gate was raised from 10% to 20%. OpenAI's step-2 runs produced up to 18% malformed outputs (for example a repeated JSON field); Grok produced none. Errors stay a separate column in every table and are never counted as correct or wrong. `strict_schema` stays off.
- **Offline, no model calls (with a second person checking 10):** label each pilot question that isn't answered correctly as *misread*, *right reading but wrong tool*, *gave up although answerable* or *malformed output*. Do it for the 8B traces and for the R2 runs. This is the plain-language version of step 3.

## Step 4 — The bigger, new test · Arunima · build **Tue Dec 8**, run **Wed Dec 9**

**Build** `src/causalbridge/benchmark/holdout.py`. It reuses `generator.py` and `witness.py`.

| Item | Spec |
|---|---|
| Graphs | **30 new graph groups (G011–G040)** with seeds never used before, covering the same shapes as the pilot (confounder, mediator, collider, …) |
| Questions | **About 150**, with the same mix of answerable and unanswerable questions and the same mix of what the model is shown (graph only / partial / full tables) |
| Wording | every question type in its **old template** wording **and** 2–3 **rewordings** (see below) |
| Named examples | 5 questions with real names (smoking → tar → cancer; drug / severity / recovery) for the report's examples |
| Files | `data/holdout/track_a_holdout.jsonl` (what the model sees); `data/oracle/track_a_holdout_oracle.jsonl` (answer key, kept separate) |
| Tests | `tests/test_holdout.py`: same seed gives the same file; the answer key never appears in the model's file; the answerable/unanswerable labels hold. Then run the existing leakage check |
| Fallback | if time runs short, report only **the first 20 graph groups (~100 questions)**. Decided now, before any run |

**Rewordings must be truly new.** A teammate who hasn't read the question-check rules reviews them. Nobody edits them after any run.

| Question type | Old template | Example rewordings |
|---|---|---|
| Direction | "Does changing X from 0 to 1 increase Y?" | "If we set X to 1 instead of 0, does Y become more likely?" · "Would forcing X on raise the chance of Y?" |
| Size | "What is the effect of changing X from 0 to 1 on Y?" | "By how much does Y change if X goes from 0 to 1?" |
| One probability | (not in the pilot) | "What is the probability that Y = 1 if we set X to 1?" |
| Path | "Is there a directed path from X to Y?" | "Can X influence Y through some chain of causes?" |
| Reverse | "Does changing Y from 0 to 1 affect X?" | "If we intervene on Y, does X change?" |

**Using what steps 1–3 found:** before any step 4 run, write into the protocol which rung is the **main result** (for example R2, or R2 with the question check enforced), based on steps 1–3. Then run the same four rungs on both models, so the new test can confirm or contradict the pilot findings:

```bash
H=data/holdout/track_a_holdout.jsonl
HK=data/oracle/track_a_holdout_oracle.jsonl
for m in luna grok; do for rep in rep1 rep2 rep3; do
  scripts/run_track_a_ladder.sh $m $H $HK runs/track-a/$m/$rep           # R0 R2 O1 O2
done; done
```

- **Order on Wednesday:** OpenAI first (cheap), Grok in parallel in a second terminal. If money or time gets tight, cut Grok to 1 repeat before cutting any graphs.
- **Gate:** at **11 pm Wed**, any run that hasn't finished is left out entirely. Partial runs never go into tables.

## Size, cost and time (estimates, not measured; the first run checks them)

| | Questions | Runs (4 rungs × 2 models × 3 repeats) | Time per run | Cost |
|---|---|---|---|---|
| Steps 1–3 | 50 | 24 | ~10 min | a few dollars |
| Step 4 | ~150 | 24 | ~20–40 min | most of the total |
| **Total** | | 48 | several hours; run jobs in parallel | **about $40–50**, mostly Grok (OpenAI is cheap) |

The client prints soft spending reminders; each person's key limit is the hard cap. 30 graphs takes about the same building effort as 20, because the questions are generated by code; the hand work is the rewordings, which are the same at either size.

## Analyse · Arunima · Wed night → Thu noon

Write `scripts/analyze_track_a_ablation.py`. It reads the run traces and, **only now**, the answer keys.

**Table A1 (steps 1–3, pilot 50):** rows R0, R2, O1, O2; columns **8B (saved, R0 only) / OpenAI / Grok**. For each: correct, wrong, answers on unanswerable questions, gave up, errors, calculator ran, reading correct.

**Table A2 (step 4, new questions):** the same layout, split into **old wording** and **reworded**. The reworded numbers are the evidence.

Every row is shown **without** and **with the question check enforced**. Hosted-model numbers are the mean over 3 repeats, with the range. Compare runs question by question; compute intervals by resampling **graph groups**, not questions.

| Question | Computed as |
|---|---|
| Q1 stronger model | R0: OpenAI and Grok vs. 8B (correct answers, reading correct) |
| Q2 prompting | correct(R2) − correct(R0), per model |
| Q3 misreading / wrong tool | correct(O1) − correct(R2); correct(O2) − correct(R2), per model |
| Q4 new questions | the same differences on the new set; the question check's stopped vs. blocked answers on reworded questions |

**Figure A:** one stacked bar per run (correct / wrong / gave up / error), in two panels: pilot and new questions.

## Write the Track A section · Arunima · Thu Dec 10

About **1 page** of the 4. In order:
1. The witness example (same data, opposite effects) explains why "can't tell" is sometimes the right answer.
2. The pilot: 1 of 29 on the 8B, and the G006 walk-through in three lines.
3. Steps 1–3: what a stronger model, a better prompt and the correct reading each change (Table A1).
4. Step 4: whether it holds on new and reworded questions (Table A2, Figure A).
5. The takeaway: *"A tool is only as reliable as the reading of the question it is given; checking an answer against the model's own reading cannot catch a misreading."*

**Writing rules:** no case IDs or file names in the prose; write "in our sample" unless an interval excludes zero; say plainly that steps 2–3 are on the questions the fixes were written from.

---

## Success, failure, inconclusive (fixed before the runs)

Judged on **step 4, reworded questions**, main-result rung vs. R0, per model:

| | Main result | Question check |
|---|---|---|
| **Success** | more correct answers, **no more wrong answers**, and ≤ 1 answer on unanswerable questions | stops misread answers, blocks ≤ 1 correct answer per 10 stopped, reads ≥ 75% of the reworded wording |
| **Failure** | more wrong answers, or > 1 answer on unanswerable questions | blocks more correct answers than that, or can't read most rewordings |
| **Inconclusive** | difference of ≤ 2 questions, the interval includes zero, or the difference is smaller than the spread across repeats | too few misread answers on reworded questions to judge |

## How we will read the outcomes

| If we see… | We write… |
|---|---|
| R0 on OpenAI/Grok ≫ 8B | "A stronger model fixes much of the problem on its own." |
| R0 on OpenAI/Grok ≈ 8B | "Even stronger models fail with the original interface." |
| R2 ≫ R0, and O1 ≈ R2 | "Most of the failure was the prompt; once prompted well, the models read questions correctly." |
| O1 ≫ R2 | "Even with a good prompt, the models misread causal questions; an independent check on the reading is needed." |
| O2 ≫ R2 | "The models read the question but pick the wrong tool." |
| Pilot gains shrink on the new set | "Part of the pilot improvement came from fitting those questions" (reported honestly). |
| Check works on reworded questions | "Checking the reading against the question's own words stops misread answers without hurting correct ones." |
| Check works only on the old wording | "The check works on the wording it was built from but doesn't carry over" (a limitation). |

## Risks and fallbacks

| Risk | Fallback |
|---|---|
| One model fails or is rate-limited | The client retries network errors; finish everything on the other model and say so |
| Key limit reached | Ask Kris to raise it; cut Grok to 1 repeat before cutting graphs |
| The new test set is late | Use the first 20 graph groups (~100 questions), as decided above; never cut the rewordings |
| Runs aren't finished at the freeze | Drop them; never report partial runs |
| The section runs over 1 page | Move Figure A to the appendix (if allowed) and keep the tables |

## Not in this round (after the course)

- **Retries with corrective feedback.** These need a separately logged stage whose feedback comes only from the question's wording. Never show the correct answer or operation.
- **A "can this be answered?" oracle run.** Only worth adding if needless giving-up still dominates.
- More wordings, larger graphs, more question types, and more model families.

## Timeline

| When | Done |
|---|---|
| **Tue Dec 8** | Keys work on both models · protocol frozen · steps 1–3 started on the pilot 50 · new test set built, reviewed and frozen |
| **Wed Dec 9** | Steps 1–3 finished by morning · step 4 runs · **11 pm results freeze** |
| **Thu Dec 10** | Tables by noon · Track A section in the full draft by 6 pm · **done by night** |
| **Fri Dec 11** | Buffer; submit |
