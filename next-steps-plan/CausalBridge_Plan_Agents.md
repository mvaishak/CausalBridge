# CausalBridge — Detailed Plan for Agents

*This is the single source of truth for the final report. It replaces the earlier `CausalBridge_Final_Report_Plan`, `CausalBridge_Research_Audit_Plan` and `Track_A_Fix_Review_Note`. The one-page human plan summarizes it. If the two disagree, this document wins; tell the team about the disagreement.*

**Deadline:** Fri Dec 11 2026, end of day. **Target:** everything done Thu Dec 10 night.

**Report:** at most 4 pages plus references. Plain language, one concrete example per section.

**Team and owners:**
- **Arunima:** Track A benchmark and analysis, lead editor.
- **Vaishak:** parser, planner and verifier code; all live runs.
- **Anish:** ANM and diagnostics.
- **Faizah:** data roster and scoring.
- **Kris:** evidence packages, runner and reproducibility.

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
   - Save raw model responses, tool results, checker decisions, configs, the Ollama model digest, and Claude's model ID and run date.
4. **Don't invent decisions.** If a choice is not written here or by the team, stop and ask the human owner.
   - Example: the stronger model is **Claude Sonnet 5.5** because the team chose it. Don't substitute another model.
5. **Git hygiene.**
   - Commits are authored by the human owner's own git identity.
   - **No `Co-Authored-By` or AI attribution lines.**
   - Use add-only branches for new work. Don't rewrite shared branches.
   - Changes to another member's code area need that member's review.
6. **Secrets.**
   - Never commit, print or save API keys.
   - Claude credentials come from `ant auth login` or `ANTHROPIC_API_KEY` in the shell only.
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

## 1. Current state (Dec 7)

### 1.1 Repository
- **Repo:** `mvaishak/CausalBridge`.
- **Working base:** `codex/scientific-consolidation-20261122` (commit `4007f03`).
- **Plans and code patch:** branch `final-report-next-steps`, folder `next-steps-plan/`:
  - `CausalBridge_Plan_Human.md`
  - this file
  - `Track_A_v2_code.patch`
- The patch is **not applied yet**. It applies cleanly to `4007f03`, and all 1,302 tests pass with it.
- **Research record** (read before changing anything):
  - `docs/research/experiment-registry.md`
  - `RESEARCH_EVIDENCE_LEDGER.md`
  - `limitations.md`
  - `docs/reviews/*`

### 1.2 What the patch adds (owner: Vaishak to review and apply)

| File | What it does |
|---|---|
| `llm/parser.py` | Prompt **v2** alongside the untouched v1. It defines the 5 question types with one example each, shows the question-type → tool table, keeps `adjustment_set` empty unless the question names a set, and doesn't push the planner to abstain. |
| `pipeline.py` | Adds three options. `abstain_stage` = `plan` (original) or `after_check` (run the evidence check and the tool first, then let the model decide). `tool_selection` = `model` or `canonical` (rung O2). `question_check` = `record` or `enforce` (Fix 3). The trace gains `plan_abstained`, `question_check` and `question_check_mode`. |
| `llm/tool_planner.py` | `canonical_proposal()`, used by O2. |
| `verifier/question_form.py` (new) | **Fix 3, the question check.** See §1.4. |
| `llm/anthropic_client.py` (new) | Claude Sonnet 5.5 via the official `anthropic` SDK. Sends the same JSON schema as structured output. Thinking is `between_tools` (off) or `adaptive`. Sends **no temperature or seed**, because Claude rejects them. |
| `llm/api_client.py` (new) | A generic OpenAI-compatible client (not used for the report), and `model_from_config_file()`, which picks Ollama, Claude or generic from the config's `endpoint`. |
| `cli.py` | Flags: `--prompt-version {1.0,2.0}`, `--abstain-stage`, `--tool-selection`, `--gold-queries FILE` (O1), `--question-check {record,enforce}`. |
| `configs/track-a-v2-8b{,-think}.json` | Qwen3-8B, same digest as the original run. |
| `configs/track-a-v2-api{,-think}.json` | `claude-sonnet-5-5`, thinking off / adaptive. |
| `scripts/run_track_a_ladder.sh` | Runs the rungs (§3.3). Never overwrites outputs. |
| `scripts/replay_question_check.py` | Runs Fix 3 offline on any saved trace file. |
| Tests | `test_track_a_v2.py`, `test_api_client.py`, `test_anthropic_client.py`, `test_question_form.py`. One test checks that v1 reproduces the archived prompts **exactly**. |

**Apply and verify:**
```bash
git checkout -b final-report-runs codex/scientific-consolidation-20261122
git apply next-steps-plan/Track_A_v2_code.patch
uv sync --extra anm --extra claude
uv run pytest
uv run ruff check src tests scripts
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
| DEV-A | DEV | Prompt v2 sanity check | G001–G010 only | before the freeze |
| CF-A | CF | Track A ladder (§3.3) | new holdout | Wed Dec 9 |
| CF-B | CF | Sachs E1–E4 × 8B / Claude; frozen ANM | new Sachs roster | Wed Dec 9 |
| DX-C | DX (optional) | Prepared synthetic hint study v1: 24 mechanisms, 4 arms, 96 calls. Locked to the exact Qwen3-8B digest, so it runs **as is on DSMLP only** (Claude would need a new frozen v2 protocol). | prepared ZIP | only if time |

---

## 3. Work packages

### WP0 — Freeze the protocol (Arunima; all five sign off) — **Tue Dec 8, before any run**

Write `docs/research/final-protocol.md` and commit it. It must contain everything below.

**Hypotheses:**
- **HA1:** prompt v2 + `after_check` raises correct yield on answerable holdout questions compared with R0.
- **HA2:** Claude Sonnet 5.5 (R4) raises it further.
- **HA3:** Fix 3 in `enforce` mode stops releases from misread questions on **reworded** questions without blocking correct readings.
- **HB1:** on Sachs, E4 doesn't lower wrong-answer yield compared with E3.
- **HB2:** Claude departs from ANM's arrow more often than the 8B model.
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
- **Inconclusive:** the difference is 2 questions or fewer, or the interval includes 0.
- **Fix 3 success:** on reworded questions it stops misread releases while blocking at most 1 correct answer for every 10 misread answers it stops, **and** it can read at least 75% of the reworded questions (`form_unrecognized` below 25%). Otherwise report it as "works only on the template wording".

**Settings:**
- **8B:** `qwen3:8b` digest `500a1f06…`, temperature 0, seed 261.
- **Claude:** `claude-sonnet-5-5`. It has no temperature or seed, so it runs **3 times**; report the mean and range.
- **Token budgets:** Track A 8192 in / 1024 out (4096 out with thinking on; 8192 for Claude adaptive).
- **ANM:** the existing 512-row config, threshold 0.001, **unchanged**.

**Development/test rule:**
- G001–G010 and all Tübingen pairs are development data only.
- Prompt v2 was tuned on G001–G010 and on nothing else.

**Hashes:** record SHA-256 for the holdout cases, the holdout oracle and the Sachs roster/labels.

### WP1 — Apply the patch (Vaishak) — Tue Dec 8
1. Apply the patch as in §1.2 and get all tests passing.
2. Smoke test on G001–G010 (development data, **not evidence**):
   - R2 on 8B: 5 questions.
   - R4 on Claude: 5 questions. Measure the cost per question.
3. **Gate:** the smoke runs finish with fewer than 10% planning or schema errors.
   - If Claude rejects the JSON schema, set `"structured_output": "none"`; the pipeline still validates the schema itself.
   - If Claude still fails by Wed noon, use R3 (8B with thinking) as the "stronger reasoning" arm and say so.

### WP2 — Track A holdout (Arunima) — Tue Dec 8
- **New file:** `src/causalbridge/benchmark/holdout.py`, reusing `generator.py` and `witness.py`.
- **Outputs:**
  - `data/holdout/track_a_holdout.jsonl` (public fields only);
  - `data/oracle/track_a_holdout_oracle.jsonl` (kept separate).
- **Spec:**
  - 20 new graph groups (G011–G030) with **unused seeds**, about 100 questions with the same answerable/unanswerable mix.
  - Every question type appears both in the old template wording **and in 2–3 rewordings** that are not in the prompt or in Fix 3's rule-writing set. Examples:
    - "If we set X to 1 instead of 0, does Y become more likely?"
    - "Would forcing X on raise the chance of Y?"
    - "Can X influence Y through some chain of causes?"
    - "What is the probability that Y = 1 if we set X to 1?"
  - Add 5 cases with named variables (for example smoking → tar → cancer) for the report's examples.
- **Rewording rule:** write the rewordings **before** looking at Fix 3's code paths, and have someone other than the Fix 3 author review them. Don't edit them after any run.
- **Tests:** `tests/test_holdout.py` for reproducibility, oracle separation and answerability labels. Run the existing leakage check.

### WP3 — Track A ladder runs (Vaishak) — Wed Dec 9

Each rung changes one thing from the one before.

| Rung | Prompt | Abstain | Model / thinking | What it isolates |
|---|---|---|---|---|
| **R0** | v1 | plan | 8B / off | Replicates the original on new questions |
| R1 | v2 | plan | 8B / off | The prompt wording |
| **R2** | v2 | after_check | 8B / off | The abstention protocol |
| R3 | v2 | after_check | 8B / on | Thinking |
| **R4** | v2 | after_check | **Claude Sonnet 5.5** / off | A stronger model |
| R5 | v2 | after_check | Claude / adaptive | The best configuration |
| **O1** | correct query given | after_check | 8B / off | **Interpretation:** the upper bound if the question were never misread |
| O2 | v2 parse; code picks the tool | after_check | 8B / off | Parsing vs. planning |

- **Core rungs (must run):** R0, R2, O1, R4 (R4 × 3 repeats). The others only if time allows.
- **Fix 3 runs in `record` mode on every rung.** It costs nothing extra and makes the "with check" columns possible.
```bash
scripts/run_track_a_ladder.sh data/holdout/track_a_holdout.jsonl \
  data/oracle/track_a_holdout_oracle.jsonl runs/track-a-ladder R0 R2 O1 R4
```
- Repeat R4 into `runs/track-a-ladder-r2/` and `-r3/`.
- **Compute:**
  - 8B: about 11 s per question, so about 20 min per rung on DSMLP (small GPU class).
  - Claude: about 300 calls per rung on 100 questions, about $4–6 per repeat.
- **Gate:** at the 11 pm freeze, any rung not finished is dropped from the tables, never partially reported.

### WP4 — Track A analysis (Arunima) — Wed night / Thu
- **Write** `scripts/analyze_track_a_ablation.py`. It reads the rung traces and the holdout oracle (after the runs) and writes Table A plus Figure A.
- **Table A** (one row per rung):
  - correct / wrong releases on answerable questions;
  - abstentions on unanswerable questions;
  - execution errors;
  - the tool-ran rate;
  - parse accuracy;
  - the same outcomes with Fix 3 enforced.
- **Reporting rules:**
  - Split the results by **template vs. reworded** wording. The reworded numbers are the evidence.
  - Pair the comparisons by question. Use a bootstrap grouped by graph group.
- **Interpretation:**
  - O1 − R2 = the cost of **misreading**.
  - R2 − R0 (and R1 − R0) = the cost of **prompting/protocol**.
  - R4 − R2 = the effect of the **model**.
- **Wording for either outcome:**
  - If prompting closes the gap: "most lost answers came from the interface."
  - If O1 still beats R2/R4: "even a stronger model misreads causal questions, so the system needs an independent check on the reading."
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
  - Claude may know this network from training (memorization risk), so E1 (names only) vs. E2 (anonymous data) becomes a finding.
  - Skewed data and feedback loops break ANM's assumptions.

### WP6 — Frozen ANM on Sachs (Anish) — Wed Dec 9
- Run `causalbridge anm-run` with the frozen config (**no retuning**) on every roster pair → `artifacts/final-delivery/sachs/anm/`.
- Pre-register the noise-spread check (`evaluation/anm_real_noise.py`). Report how many pairs break the equal-noise assumption and whether ANM is wrong more often on them. Descriptive counts only.
- **Offline (DX-B1):** a risk–coverage curve over margin size on the saved 17 + 38 decisions. State in the report that the margin is a **preference, not a probability**.

### WP7 — Track B packages and runs (Kris: packages and runner; Vaishak: live runs) — Wed Dec 9
- Build E1–E4 for Sachs with `discovery/evidence.py` / `study.py`, using the same orientation rules and row display.
- Generalize `scripts/run_final_track_b_38.py` into `scripts/run_track_b_holdout.py --dataset sachs --config …`. Use `model_from_config_file()` so the Claude configs work.
- Run E1–E4 × S0 on 8B thinking-off and Claude thinking-off (Claude × 3 repeats if the budget allows): about 136 calls per model per repeat. Run S1/S2 only if time allows.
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

### WP9 — Offline diagnostics (Arunima: DX-A1; Anish: DX-B1; Vaishak: DX-B2) — Tue/Wed, no compute
- **DX-A1:** hand-label the 48 traces using the categories in §2, with a second person checking 10 of them.
- **DX-B2:** inspect the 3 correct answers the checker removed. If they were removed for number formatting, recommend a tolerance change for **future** runs only; don't apply it to frozen runs.
- Diagnostics D1–D3 from the midterm go into the report at about 0.5 page with one figure, plus the Sachs noise check as their real-data link.

### WP10 — The report (lead editor: Arunima) — Thu Dec 10
- **Base:** the midterm Overleaf (acmart). Not `report/CausalBridge-final.md`.

| § | Content | Pages | Writer / reviewer |
|---|---|---|---|
| 1 | Intro: motivation, the drug example, the trust claim, responses to the professor | 0.6 | Kris / Vaishak |
| 2 | System and setup in plain words; two-track figure | 0.4 | Kris / Arunima |
| 3 | Track A: the witness example; **prompting vs. misreading** (Table A); the question check | 1.0 | Arunima (+Vaishak) / Anish |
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
   - `uv sync --extra anm --extra claude`
   - `bash scripts/verify-final.sh` (no model calls)
   - one command per live experiment
3. `verify-final.sh` checks the hashes of the holdout, the Sachs roster and the new artifacts. CI must pass.
4. State in the README that Claude runs can't be made repeatable, so the saved outputs are the record.

---

## 4. Timeline and gates

| When | Must be true |
|---|---|
| **Tue Dec 8, noon** | Decided: whose Claude account runs the jobs; DSMLP booked; whether an appendix is allowed |
| **Tue Dec 8, night** | WP0 frozen and hashed; WP1 smoke passed; WP2 holdout + WP5 roster frozen; writing started |
| **Wed Dec 9** | WP3, WP6, WP7 runs. **11 pm: results freeze** (unfinished runs are dropped) |
| **Thu Dec 10** | WP4, WP8 tables by noon; full draft 6 pm; 4-page cut, plain-language pass, clean-clone check, tag. **Done by night** |
| **Fri Dec 11** | Buffer only; submit |

**Budget:** Claude about $20–40 in total (set a spending cap in the Claude Console). DSMLP about 4–6 GPU-hours.

---

## 5. Risks and fallbacks

| Risk | Fallback |
|---|---|
| Claude errors, rate limits or schema rejection | The SDK retries; use `structured_output: none`; after Wed noon, fall back to R3 and say so |
| DSMLP unavailable | Run R0/R2/O1 on Claude instead, so prompting vs. misreading is still measured within one model; state that the 8B comparison is missing |
| Sachs labels disputed | Keep only edges everyone agrees on; fewer pairs is fine; report the exact number |
| v2 or Fix 3 doesn't help | That's a result. O1/O2 and the unrecognized rate show why |
| Page overflow | Cut D2/D3 first, then related work. Keep Tables A and B and the witness example |

---

## 6. Suggestions from the next-phase brief: flags

| # | Suggestion | Verdict |
|---|---|---|
| F1 | Corrective feedback + retries | **Conflicts** with the "generate once, never retry" design, and risks leaking the right operation. Later: a separately logged stage whose feedback comes only from question-wording rules; report first-try and after-retry results separately |
| F2 | Oracle rungs | **Already built** (O1/O2). Add an answerability rung only if needless abstention dominates |
| F3 | Larger models / thinking | Track B thinking was done (didn't fix copying); Track A is in R3/R5. Memorization risk: check E1 |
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
- **Across models:** full Track B on Claude, plus a second model family; hint study v2 under a new frozen protocol.
- **Verification levels 3–5 (Track B):**
  - the answer agrees with its own justification;
  - statistical adequacy, reusing the ANM adequacy outputs;
  - sufficiency of evidence.
  - Compare against no-checker and simple-gate baselines, with injected **and** natural errors reported separately.
- **Corrective retries** (F1), once DX-A1 shows that recoverable errors are common.
