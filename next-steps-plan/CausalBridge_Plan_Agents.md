# CausalBridge — Detailed Plan for Agents

*This is the single source of truth for the final report. It replaces the earlier `CausalBridge_Final_Report_Plan`, `CausalBridge_Research_Audit_Plan` and `Track_A_Fix_Review_Note`. The one-page human plan summarizes it. If the two disagree, this document wins; tell the team about the disagreement.*

**Deadline:** Fri Dec 11 2026, end of day. **Target:** everything done Thu Dec 10 night.

**Report:** at most 4 pages plus references. Plain language, one concrete example per section.

**Team and owners:**
- **Arunima:** all of Track A end to end (code, test set, runs, analysis); lead editor.
- **Vaishak:** report writing and review only. No runs depend on him, and nothing runs on DSMLP.
- **Anish:** ANM and diagnostics.
- **Faizah:** data roster and scoring.
- **Kris:** hosted-model client and keys, evidence packages, runner and reproducibility.

---

## 0. Rules every agent must follow

1. **Never leak benchmark answers into inference.**
   - Oracle files (`data/oracle/*`, `oracle.jsonl`, `private-oracle.json`, label columns) may be read **only after** a run, for scoring.
   - The only exception is the declared diagnostic rungs: O1 reads only `case_id` + `query`.
   - Nothing deployable (prompts, the question check, release rules) may use labels.
2. **Freeze before running.**
   - The protocol, the holdout set, the Sachs roster and the success criteria are committed and hashed **before** the first confirmatory run.
   - Never change a criterion, prompt, threshold or case list after seeing results.
   - If a change is unavoidable, record it as a protocol deviation.
3. **Preserve evidence.**
   - Never modify or overwrite existing `artifacts/`.
   - Every run writes to a **new** output path.
   - Save raw model responses, tool results, checker decisions, configs, and the model ID the API returned, with the run date.
4. **Don't invent decisions.** If a choice is not written here or by the team, stop and ask the human owner.
   - Example: the models are the ones Kris set up and tested: **`gpt-5.6-luna`** (OpenAI) and **`grok-4.20-0309-non-reasoning`** (Grok); Track A runs on both. Don't substitute another model, and don't run Qwen3-8B or anything on DSMLP.
5. **Git hygiene.**
   - Commits are authored by the human owner's own git identity.
   - **No `Co-Authored-By` or AI attribution lines.**
   - Use add-only branches for new work. Don't rewrite shared branches.
   - Changes to another member's code area need that member's review.
6. **Secrets.**
   - Never commit, print or save API keys.
   - Each person uses their own key from Kris, kept only in `OPENAI_API_KEY` / `XAI_API_KEY` in the shell or a gitignored `.env`. Install the secret-scanning hook (`uvx pre-commit install`).
   - Don't put personal details (logins, emails) in commits, docs or artifacts.
7. **Report honestly.**
   - Correct, wrong, abstain and failed are always separate counts.
   - Partial runs never go into tables.
   - Negative results are reported.
   - "Improves" and "reliable" are used only when an interval excludes 0; otherwise say "in our sample".
8. **Independent units.**
   - Track A: graph groups.
   - Track B: pairs, grouped by source.
   - Repeats, splits and prompt variants are **not** new cases.

---

## 1. Current state (Dec 8)

### 1.1 Repository
- **Repo:** `mvaishak/CausalBridge`.
- **Working base:** `codex/scientific-consolidation-20261122` (commit `4007f03`).
- **Hosted-model client (Kris):** branch `kris/api-adapter`, draft PR #23 into the working base. It adds `llm/api_client.py` (OpenAI and xAI), `causalbridge doctor`, secret scanning and soft spend reminders. Setup: `docs/api-models.md`.
- **Track A code (Arunima):** branch `arunima/track-a-hosted-model`, draft PR #24 into the working base. It is stacked on #23 and uses Kris's client unchanged. All 1,312 offline tests pass.
- **Plans:** branch `final-report-next-steps`, folder `next-steps-plan/`:
  - `CausalBridge_Plan_Human.md`
  - this file
  - `CausalBridge_TrackA_Next_Steps.md`
  - `Track_A_v2_code.patch` (**superseded** by PR #24; kept only for the record)
- **Research record** (read before changing anything):
  - `docs/research/experiment-registry.md`
  - `RESEARCH_EVIDENCE_LEDGER.md`
  - `limitations.md`
  - `docs/reviews/*`

### 1.2 What PR #24 adds (owner: Arunima)

| File | What it does |
|---|---|
| `llm/parser.py` | Prompt **v2** alongside the untouched v1. It defines the 5 question types with one example each, shows the question-type → tool table, keeps `adjustment_set` empty unless the question names a set, and doesn't push the planner to abstain. |
| `pipeline.py` | Adds three options. `abstain_stage` = `plan` (original) or `after_check` (run the evidence check and the tool first, then let the model decide). `tool_selection` = `model` or `canonical` (rung O2). `question_check` = `record` or `enforce` (Fix 3). The trace gains `plan_abstained`, `question_check` and `question_check_mode`. |
| `llm/tool_planner.py` | `canonical_proposal()`, used by O2. |
| `verifier/question_form.py` (new) | **Fix 3, the question check.** See §1.4. |
| `cli.py` | Flags: `--prompt-version {1.0,2.0}`, `--abstain-stage`, `--tool-selection`, `--gold-queries FILE` (O1), `--question-check {record,enforce}`, on top of Kris's hosted-model loading. |
| `configs/track-a-gpt-5.6-luna.json` | Main model, frozen: `gpt-5.6-luna`, reasoning effort low, seed 261. |
| `configs/track-a-grok-4.20.json` | Second model, frozen: `grok-4.20-0309-non-reasoning`, temperature 0. |
| `scripts/run_track_a_ladder.sh` | `MODEL INPUT GOLD OUT [RUNG…]`, with MODEL `luna` or `grok`. Runs R0, R2, O1 and O2 by default. Never overwrites outputs. |
| `scripts/replay_question_check.py` | Runs Fix 3 offline on any saved trace file. |
| Tests | `test_track_a_v2.py`, `test_question_form.py`. One test checks that v1 reproduces the archived prompts **exactly**. |

**Set up and verify:**
```bash
git checkout arunima/track-a-hosted-model
uv sync --extra anm
uv run --extra anm pytest
uv run --extra anm ruff check src tests scripts
uv run --extra anm causalbridge doctor --config configs/track-a-gpt-5.6-luna.json --probe
uv run --extra anm causalbridge doctor --config configs/track-a-grok-4.20.json --probe
```

### 1.3 Evidence so far (exact counts; sources in the evidence ledger)

**Track A (original run):**
- Qwen3-8B, 50 questions over 10 graph groups: 29 answerable, 21 unanswerable.
- Answerable questions:
  - **1 correct and 1 wrong release.**
  - 20 explicit model abstentions.
  - 4 wrong operations withheld by the verifier.
  - 3 planning errors.
- The tool ran on only 2 of 50. `compute_effect` was never chosen.
- Unanswerable questions were all handled safely: 19 abstained, 2 withheld.

**Track A interpretation:**
- The parsed question type disagrees with the correct reading on **41 of 50**.
- **G006_sign_complete** is the key example:
  - The question was "Does increasing X increase Y?", which needs a comparison of do(X=1) and do(X=0).
  - The model computed P(Y=1 | do(X=1)), a single number.
  - The tool computed it correctly, and the verifier passed it, because `check_operation` compares the operation against the **model's own** parsed type.
  - So every later stage inherits the misreading.

**Track B:**
- On the 38 Tübingen pairs, ANM alone gave 13 correct, 13 wrong and 12 abstain.
- With ANM evidence (E4), all 26 directional answers matched ANM, so the LLM added nothing over ANM.
- The checker (S2) removed 3 correct answers and 0 wrong ones.
- The checker rejects 56 of 56 injected faults. It checks citation integrity, not truth.

**ANM mechanism:**
- Independent noise: 24 correct, 0 wrong, 0 abstain.
- Noise that depends on the cause: 2 correct, 17 wrong, 5 abstain.
- Withholding rules replayed on the opened pairs swap wrong answers for lost correct ones. **None is validated.**

**Hint study v3** (17 pairs, 170 calls):
- A wrong hint gives 17/17 wrong answers with thinking off and 11/17 with thinking on.
- Warnings and thinking help partly but cost correct answers.

**No untouched real data is left.** All 38 Tübingen labels have been opened, and the roster has 0 unopened eligible pairs. A new dataset is required.

### 1.4 Fix 3 — the question check (built)

**Why it exists.** Prompting can make misreadings rarer, but it can't catch the ones that remain. Only a check against the **original wording** can.

**What it checks:**
- **What is asked**, from the wording:

| Wording | Required answer |
|---|---|
| "Does … increase/affect …?" | a direction (comparison of two interventions) |
| "What is the effect …" / "how much" | a size |
| "probability/chance/P(…)" | one intervention's probability |
| "path/reach" | reachability |
| "adjust/backdoor/control for" | adjustment validity |

- **The roles:** the cause must be the variable the question changes. For example, "Does changing Y affect X?" means cause = Y.

**Reason codes:**
- `question_quantity_mismatch`: the wrong quantity, as in G006.
- `answer_form_mismatch`: a direction where a size is asked for, or the reverse.
- `variable_role_mismatch`: cause and outcome are swapped.
- `form_unrecognized`: the wording couldn't be read. **This never blocks.**

**What it doesn't do:** it reads only the question and the graph's variable names. It never answers or repairs anything.

**Replay on the 50 saved traces** (`scripts/replay_question_check.py`):
- It flags exactly the 41 misread parses.
- It stops the one wrong release (G006) and blocks 0 correct answers.
- The correct readings of all 50 questions pass.
- **This is in-sample:** the rules were written from these templates. The reworded holdout is the real test.

---

## 2. Experiment register

Every experiment is one of three types:
- **Diagnostic (DX):** isolates where things fail.
- **Development (DEV):** compares fixes on already-opened cases.
- **Confirmatory (CF):** frozen rules, unseen cases, run once.

| ID | Type | Question | Cases | Status |
|---|---|---|---|---|
| DX-A1 | DX | How do the 48 non-correct Track A traces split into misread / wrong operation / needless abstention / malformed output? | saved 50 | to do, offline |
| DX-A2 | DX | Fix 3 on the saved traces | saved 50 | **done** (§1.4) |
| DX-B1 | DX | Does a bigger ANM margin go with fewer errors? (risk–coverage curve) | saved 17 + 38 | to do, offline |
| DX-B2 | DX | The 3 correct E4 answers the checker removed: were the rules too strict? | saved 38 | to do, offline |
| DEV-A1 | DEV | Track A steps 1–3: R0, R2, O1, O2 on OpenAI and Grok vs. the saved 8B. Shows where the failure is; in-sample for prompt v2 and Fix 3 | pilot 50 | Tue night – Wed morning |
| CF-A | CF | Track A step 4: the same rungs on both models | new holdout (30 graphs, ~150 questions) | Wed Dec 9 |
| CF-B | CF | Sachs E1–E4 × `gpt-5.6-luna` (and Grok if time); frozen ANM | new Sachs roster | Wed Dec 9 |
| DX-C | DX | Prepared synthetic hint study v1. It is locked to the exact Qwen3-8B digest, so it is **dropped** this round (no 8B runs) | prepared ZIP | dropped |

---

## 3. Work packages

### WP0 — Freeze the protocol (Arunima; all five sign off) — **Tue Dec 8, before any run**

Write `docs/research/final-protocol.md` and commit it. It must contain everything below.

**Hypotheses:**
- **HA1:** prompt v2 + `after_check` (R2) raises correct yield on answerable holdout questions compared with R0, on each model.
- **HA2:** on the 50 pilot questions with the original setup (R0), OpenAI and Grok each read the question type correctly more often than the saved 8B run (9 of 50).
- **HA3:** Fix 3 in `enforce` mode stops releases from misread questions on **reworded** questions without blocking correct readings.
- **HB1:** on Sachs, E4 doesn't lower wrong-answer yield compared with E3.
- **HB2:** on Sachs, `gpt-5.6-luna` with E4 still copies ANM's arrow on most directional answers (compare the 8B's 26/26 on Tübingen).
- **Safety constraint:** at most 1 release on unanswerable questions per condition.

**Metrics** (as defined in the midterm):
- correct-answer yield;
- wrong-answer yield;
- coverage;
- selective risk (wrong answers ÷ answers given);
- abstention on unanswerable questions;
- execution errors, counted separately.

Track A also reports:
- parse accuracy (correct question type and roles);
- the tool-ran rate;
- all outcomes **with and without** Fix 3 enforced.

**Success criteria** (Track A, paired by question, interval grouped by graph group):
- **Success:** more correct releases than R0, no more wrong releases, and the safety constraint holds.
- **Failure:** more wrong releases, or the safety constraint is broken.
- **Inconclusive:** the difference is 2 questions or fewer, the interval includes 0, or it is smaller than the spread across repeats.
- **Fix 3 success:** on reworded questions it stops misread releases while blocking at most 1 correct answer for every 10 misread answers it stops, **and** it can read at least 75% of the reworded questions (`form_unrecognized` below 25%). Otherwise report it as "works only on the template wording".

**Settings:**
- **OpenAI:** `gpt-5.6-luna`, reasoning effort low, seed 261, 4,096 output tokens (`configs/track-a-gpt-5.6-luna.json`).
- **Grok:** `grok-4.20-0309-non-reasoning`, temperature 0, seed 261 (`configs/track-a-grok-4.20.json`).
- **Both models run every Track A rung.**
- **Repeats:** hosted models don't repeat exactly, even at temperature 0 with a seed. Every run is done **3 times**; report the mean and range.
- **The 8B results are the saved pilot traces only.** Nothing is rerun on Qwen3-8B or DSMLP.
- **ANM:** the existing 512-row config, threshold 0.001, **unchanged**.

**Development/test rule:**
- G001–G010 and all Tübingen pairs are development data only.
- Prompt v2 was tuned on G001–G010 and on nothing else.

**Hashes:** record SHA-256 for the holdout cases, the holdout oracle and the Sachs roster/labels.

### WP1 — Set up (Arunima) — Tue Dec 8
1. Get personal OpenAI and xAI keys from Kris and pass `causalbridge doctor --probe` on both configs (§1.2).
2. The first real run (OpenAI, R0, pilot 50) doubles as the smoke test. **Gate:** fewer than 20% planning or schema errors. If a model rejects the schema, record it and ask Kris about `strict_schema`; don't change the prompt. **Deviation (Tue Dec 8, decided by Arunima after the step-2 runs):** the gate was raised from 10% to 20%. OpenAI's step-2 runs produced up to 18% malformed outputs (for example a repeated JSON field); Grok produced none. Errors stay a separate column in every table and are never counted as correct or wrong. `strict_schema` stays off.

### WP2 — Track A holdout (Arunima) — Tue Dec 8
- **New file:** `src/causalbridge/benchmark/holdout.py`, reusing `generator.py` and `witness.py`.
- **Outputs:**
  - `data/holdout/track_a_holdout.jsonl` (public fields only);
  - `data/oracle/track_a_holdout_oracle.jsonl` (kept separate).
- **Spec:**
  - **30 new graph groups (G011–G040)** with **unused seeds**, **about 150 questions** with the same answerable/unanswerable mix.
  - **Fallback, fixed now:** if time runs short, report only the first 20 graph groups (~100 questions).
  - Every question type appears both in the old template wording **and in 2–3 rewordings** that are not in the prompt or in Fix 3's rule-writing set. Examples:
    - "If we set X to 1 instead of 0, does Y become more likely?"
    - "Would forcing X on raise the chance of Y?"
    - "Can X influence Y through some chain of causes?"
    - "What is the probability that Y = 1 if we set X to 1?"
  - Add 5 cases with named variables (for example smoking → tar → cancer) for the report's examples.
- **Rewording rule:** write the rewordings **before** looking at Fix 3's code paths, and have someone other than the Fix 3 author review them. Don't edit them after any run.
- **Tests:** `tests/test_holdout.py` for reproducibility, oracle separation and answerability labels. Run the existing leakage check.

### WP3 — Track A runs (Arunima) — Tue night – Wed Dec 9

Four steps, each building on the last. Every rung runs on **both** OpenAI and Grok, **× 3 repeats**.

| Step | Questions | Rungs | What it isolates |
|---|---|---|---|
| 1. Same test, new models | pilot 50 | **R0** (v1 prompt, give up at planning) | The **model** alone: three columns, 8B (saved) / OpenAI / Grok |
| 2. Better prompting | pilot 50 | **R2** (v2 prompt, give up only after the tool) | The cost of **prompting** |
| 3. Misreading vs. wrong tool | pilot 50 | **O1** (correct reading given), **O2** (code picks the tool); Fix 3 recorded | The cost of **misreading** vs. **tool choice** |
| 4. Bigger, new test | holdout ~150 | **R0, R2, O1, O2** | Whether steps 1–3 hold on unseen and reworded questions |

- R1 (v2 prompt, give up at planning) is an extra, only if time allows.
- **Steps 1–3 are development evidence:** prompt v2 and Fix 3 were written from the pilot 50. Only step 4 is confirmatory.
- **Before step 4 runs,** write into the protocol which rung is the main result, chosen from steps 1–3.
- **Fix 3 runs in `record` mode on every rung.** "With the check" is computed offline.
```bash
for m in luna grok; do for rep in rep1 rep2 rep3; do
  scripts/run_track_a_ladder.sh $m data/pilot/track_a_10_groups.jsonl \
    artifacts/final-delivery/track-a-live/oracle.jsonl runs/track-a-pilot/$m/$rep
  scripts/run_track_a_ladder.sh $m data/holdout/track_a_holdout.jsonl \
    data/oracle/track_a_holdout_oracle.jsonl runs/track-a/$m/$rep
done; done
```
- **Cost and time (estimates, checked on the first run):** 48 runs in total, about $40–50, mostly Grok. Pilot runs take ~10 min each and holdout runs ~20–40 min; run both models in parallel. If tight, cut Grok to 1 repeat before cutting graphs.
- **Gate:** at the 11 pm freeze, any rung not finished is dropped from the tables, never partially reported.

### WP4 — Track A analysis (Arunima) — Wed night / Thu
- **Write** `scripts/analyze_track_a_ablation.py`. It reads the rung traces and the oracles (after the runs) and writes Tables A1 and A2 plus Figure A.
- **Table A1 (steps 1–3, pilot 50):** rows R0, R2, O1, O2; columns 8B (saved, R0 only) / OpenAI / Grok.
- **Table A2 (step 4, holdout):** the same layout, split into template vs. reworded wording. The reworded numbers are the evidence.
- **Each cell:** correct / wrong releases on answerable questions; releases on unanswerable questions; abstentions; execution errors; tool-ran rate; parse accuracy. Shown without and with Fix 3 enforced; hosted-model numbers are the mean and range over 3 repeats.
- **Offline labels (DX-A1):** misread / right reading but wrong tool / needless abstention / malformed, for the 8B pilot traces and the R2 runs.
- **Reporting rules:** pair the comparisons by question; use a bootstrap grouped by graph group.
- **Interpretation (per model):**
  - R0 vs. 8B = the effect of the **model**.
  - R2 − R0 = the cost of **prompting/protocol**.
  - O1 − R2 = the cost of **misreading**; O2 − R2 = the cost of **tool choice**.
  - Pilot vs. holdout = how much of the gain carries over to new questions.
- Always include: "a tool is only as reliable as the reading of the question it is given."

### WP5 — Sachs roster (Faizah) — Tue Dec 8
- **Data:** the observational CD3/CD28 condition (853 rows, 11 proteins). Record the source URL and a hash. **Don't** mix in the interventional conditions.
- **Labels:** direct edges in the consensus network that are **confirmed by the paper's interventions**. Exclude disputed edges, feedback loops and two-way pairs. That leaves about 15–17 pairs.
- **Outputs:**
  - `src/causalbridge/discovery/sachs.py` (mirrors `loader.py`);
  - `data/sachs/roster.json` (frozen, hashed);
  - `data/sachs/README.md`, recording every inclusion and exclusion.
- **Caveats for the report:**
  - It is **one source group**, so it is a case study, not broad confirmation.
  - The hosted models may know this network from training (memorization risk), so E1 (names only) vs. E2 (anonymous data) becomes a finding.
  - Skewed data and feedback loops break ANM's assumptions.

### WP6 — Frozen ANM on Sachs (Anish) — Wed Dec 9
- Run `causalbridge anm-run` with the frozen config (**no retuning**) on every roster pair → `artifacts/final-delivery/sachs/anm/`.
- Pre-register the noise-spread check (`evaluation/anm_real_noise.py`). Report how many pairs break the equal-noise assumption and whether ANM is wrong more often on them. Descriptive counts only.
- **Offline (DX-B1):** a risk–coverage curve over margin size on the saved 17 + 38 decisions. State in the report that the margin is a **preference, not a probability**.

### WP7 — Track B packages and runs (Kris: packages and runner; live runs: owner to confirm Tue, not Vaishak) — Wed Dec 9
- Build E1–E4 for Sachs with `discovery/evidence.py` / `study.py`, using the same orientation rules and row display.
- Generalize `scripts/run_final_track_b_38.py` into `scripts/run_track_b_holdout.py --dataset sachs --config …`. Use Kris's `model_from_config_file()` so the hosted-model configs work.
- Run E1–E4 × S0 on `gpt-5.6-luna` × 3 repeats (Grok if time): about 136 calls per repeat. Compare with the saved 8B Tübingen runs; don't rerun the 8B. Run S1/S2 only if time allows.
- Output to `artifacts/final-delivery/sachs/`.
- **Optional, only if the core runs finish by Wed noon:**
  - **E4w arm:** ANM plus the cue-study-v3 warning wording.
  - **Checker fixes** (record each as a protocol change):
    - D1016: inject `package_digest` in code instead of asking the model to copy it.
    - D1018: declare the display precision and citation tolerance.

### WP8 — Track B scoring (Faizah) — Wed night / Thu
- **Table B:** Tübingen 38 (existing) next to Sachs. Rows: E1 / E2 / E3 / E4 (/E4w) and ANM-only. Columns: correct / wrong / abstain / failed, for each model.
- **Also report:**
  - the LLM–ANM agreement rate for each model;
  - E1 vs. E2 (memorization).
- Sachs has no source weights, so report unweighted counts with a bootstrap over pairs, labeled exploratory.

### WP9 — Offline diagnostics (Arunima: DX-A1; Anish: DX-B1 and DX-B2) — Tue/Wed, no compute
- **DX-A1:** hand-label the 48 traces using the categories in §2, with a second person checking 10 of them.
- **DX-B2:** inspect the 3 correct answers the checker removed. If they were removed for number formatting, recommend a tolerance change for **future** runs only; don't apply it to frozen runs.
- Diagnostics D1–D3 from the midterm go into the report at about 0.5 page with one figure, plus the Sachs noise check as their real-data link.

### WP10 — The report (lead editor: Arunima) — Thu Dec 10
- **Base:** the midterm Overleaf (acmart). Not `report/CausalBridge-final.md`.

| § | Content | Pages | Writer / reviewer |
|---|---|---|---|
| 1 | Intro: motivation, the drug example, the trust claim, responses to the professor | 0.6 | Kris / Vaishak |
| 2 | System and setup in plain words; two-track figure | 0.4 | Kris / Arunima |
| 3 | Track A: the witness example; steps 1–3 on the pilot (Table A1: 8B / OpenAI / Grok); step 4 on new questions (Table A2); the question check | 1.0 | Arunima / Anish |
| 4 | Track B: Tübingen + Sachs + model comparison (Table B) | 0.9 | Faizah / Kris |
| 5 | Why answers go wrong: D1–D3 + the Sachs noise check | 0.6 | Anish (+Vaishak) / Faizah |
| 6 | Limits, deployment implication, conclusion | 0.5 | Vaishak / Arunima |
| — | Reproducibility + AI-assistance disclosure | 4 lines | Kris |

**Writing rules:**
- Define each technical term once.
- In prose, write E2/E3/E4 as "data only / names + data / + statistical hint".
- No case IDs or file names in the prose.
- One repo link, to the final tag.
- The same numbers appear in the abstract, results and conclusion.

**Trust claim template** (fill in after the freeze):
> "With [interface] and [model], a tool-using LLM answers __% of answerable known-graph questions correctly while releasing __ answers on unanswerable ones; checking the model's reading against the question [stops/does not stop] misread answers on reworded questions. On unseen real data, a statistical hint [does/does not] reduce wrong answers, and the model [still copies/sometimes overrides] it. Citation checks confirm what was cited, not whether it is true."

### WP11 — Reproducibility (Kris; final check by Vaishak) — Thu Dec 10
1. Merge to `main` via a PR, fold `readme_new.md` into `README.md`, and tag `v1.0-final`.
2. README "reproduce in 3 commands":
   - `uv sync --extra anm`
   - `bash scripts/verify-final.sh` (no model calls)
   - one command per live experiment
3. `verify-final.sh` checks the hashes of the holdout, the Sachs roster and the new artifacts. CI must pass.
4. State in the README that hosted-model runs can't be made exactly repeatable, so the saved raw outputs are the record.

---

## 4. Timeline and gates

| When | Must be true |
|---|---|
| **Tue Dec 8, noon** | Everyone running models has a personal key from Kris and passes `doctor --probe`; Track B live-run owner confirmed; whether an appendix is allowed |
| **Tue Dec 8, night** | WP0 frozen and hashed; WP1 smoke passed; WP2 holdout + WP5 roster frozen; writing started |
| **Wed Dec 9** | WP3, WP6, WP7 runs. **11 pm: results freeze** (unfinished runs are dropped) |
| **Thu Dec 10** | WP4, WP8 tables by noon; full draft 6 pm; 4-page cut, plain-language pass, clean-clone check, tag. **Done by night** |
| **Fri Dec 11** | Buffer only; submit |

**Budget:** hosted models, an estimated $40–50 for Track A plus Track B's runs (measured in the smoke tests). The client gives soft reminders; each key's provider limit is the hard cap. No DSMLP.

---

## 5. Risks and fallbacks

| Risk | Fallback |
|---|---|
| One model errors, rate-limits or rejects the schema | The client retries network errors; ask Kris about `strict_schema`; after Wed noon, finish on the other model and say so |
| Key limit reached | Ask Kris to raise it; cut Grok to 1 repeat before cutting graphs, and report it |
| Sachs labels disputed | Keep only edges everyone agrees on; fewer pairs is fine; report the exact number |
| v2 or Fix 3 doesn't help | That's a result. O1/O2 and the unrecognized rate show why |
| Page overflow | Cut D2/D3 first, then related work. Keep Tables A and B and the witness example |

---

## 6. Suggestions from the next-phase brief: flags

| # | Suggestion | Verdict |
|---|---|---|
| F1 | Corrective feedback + retries | **Conflicts** with the "generate once, never retry" design, and risks leaking the right operation. Later: a separately logged stage whose feedback comes only from question-wording rules; report first-try and after-retry results separately |
| F2 | Oracle rungs | **Already built** (O1/O2). Add an answerability rung only if needless abstention dominates |
| F3 | Larger models / thinking | Track B thinking was done on the 8B (didn't fix copying); the stronger models are now `gpt-5.6-luna` and Grok (every Track A rung). Memorization risk: check E1 |
| F4 | Uncertainty warnings | **Duplicate** of cue study v3. Use its numbers as the baseline |
| F5 | ANM withholding rules | **Duplicate and risky:** already replayed on opened data. Freeze on fresh synthetic data, then test on new real data (after the course) |
| F6 | "Direction must follow the method output" | **Questionable:** rewards copying ANM. Instead: if the answer cites ANM, it must agree with the citation; disagreement is allowed when stated |
| F7 | Same-model LLM verifier | **Questionable:** its errors would line up with the answer's. Use a different model or deterministic checks |
| F8 | "Resist hints" | Always score both sides: wrong-hint following *and* correct-hint use |
| F9 | Conflicting methods as an uncertainty signal | Development only, synthetic data first |
| F10 | Fix 3 keyword rules | **Overfit in shape:** perfect on the templates it was written from. Only reworded results count |
| F11 | Sachs as confirmation | One source group, debated reference: a case study, not broad confirmation |

---

## 7. After the course (not for this report)
- **ANM reliability:** freeze release/withhold rules on a fresh synthetic panel (assumptions held vs. broken), then test once on new real data with a coverage floor fixed in advance (for example ≥ 40%).
- **Across models:** full Track B on more model families; hint study v2 under a new frozen protocol on the hosted models.
- **Verification levels 3–5 (Track B):**
  - the answer agrees with its own justification;
  - statistical adequacy, reusing the ANM adequacy outputs;
  - sufficiency of evidence.
  - Compare against no-checker and simple-gate baselines, with injected **and** natural errors reported separately.
- **Corrective retries** (F1), once DX-A1 shows that recoverable errors are common.
