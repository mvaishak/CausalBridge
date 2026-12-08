# CausalBridge Final Report — Part 1: One-Page Plan

## Where we stand
- **Final deliverable:** reproducible code + a report of **at most 4 pages** (excluding references), worth 35%. It needs a defensible conclusion with explicit boundaries and full provenance (prompts, seeds, configs, raw outputs).
- **Professor's open feedback:** the scope is narrow (given a DAG, saying X→Y is reasonable) and the writing needs less jargon and more examples. The midterm promised **a dataset the model has not seen and a stronger model**.
- **TA's question:** "Is Track A just bad prompting?" **The saved traces say: largely yes.** We must measure this and report it honestly.

## What the Track A traces show
| Finding | Number | Why |
|---|---|---|
| The causal tool **actually ran** | **2 / 50** | We barely tested tool-assisted reasoning. |
| Model abstained **at planning, before any tool** | **23 / 29** answerable | `pipeline.py` stops on a plan-stage abstain; the prompt's "null until the tool has run" reads as a cue to abstain. |
| `compute_effect` (needed for 37/50) was chosen | **0 / 50** | The prompt never shows the question-type → tool mapping; it exists only in code. |
| "Does X increase Y?" parsed as `effect_direction` | **3 / 37** | Question types are never defined; no examples. |
| Path questions parsed and planned right, then abstained | **5 / 6** | Pure protocol loss. |

**Bottom line:** the 1/29 result is mostly a **prompt and interface design** failure, not evidence about causal reasoning.

## The five must-dos (priority order)
1. **Track A "is it prompting?" test on fresh questions.** Prompt v2 (types defined with examples, type → tool table, abstain only *after* the tool runs), then change one thing at a time on **new graphs with reworded questions** (core runs R0, R2, O1, R4). G001–G010 become practice data only.
2. **Stronger model via API:** **Claude Sonnet 5.5**, chosen by the team; client built (§2b). 8B baseline stays on DSMLP, same model.
3. **New real dataset:** **Sachs et al. 2005** protein signalling (853 rows, 11 proteins, edges backed by lab interventions). Run the unchanged E1–E4 pipeline and frozen ANM.
4. **Freeze a one-page test plan before any run:** hypotheses, settings, metrics, success thresholds.
5. **Rewrite the report in 4 plain-language pages** from the midterm LaTeX: one running example per track, a subsection answering the TA, and an explicit trust claim with its limits.

*If time:* ANM + assumption-warning arm on Sachs; checker fixes (D1016, D1018); a second model family.

## Who does what (same owners as before)
| Person | Previous role | Final-report job |
|---|---|---|
| **Vaishak** | Parser, planner, verifier, live runs | Apply v2 patch + Claude client; runs **all** live jobs (8B, Claude) |
| **Arunima** | DAGs, witnesses, Track A benchmark | New Track A test questions; Track A analysis; **lead editor** |
| **Anish** | Interventions, ANM, diagnostics | Frozen ANM on Sachs; noise check; diagnostics section |
| **Faizah** | Data roster, evaluation | Sachs pairs + labels; scoring; Track B section |
| **Kris** | Packages, runner, checking | Sachs E1–E4 packages and runs; intro; rerun README; merge + tag |

## Timeline
| When | Milestone |
|---|---|
| **Tue Dec 8** | Test plan, questions, Sachs pairs frozen; patch applied; Claude sign-in works; **start writing** |
| **Wed Dec 9** | Core runs done (R0, R2, O1, R4; Sachs on 8B + Claude), outputs saved. 11 pm: **results freeze** |
| **Thu Dec 10** | Full draft by 6 pm; 4-page cut, jargon pass, clean-clone check, tag `v1.0-final`. **Done by night** |
| **Fri Dec 11** | Buffer only: final read in the morning, then submit (due end of day) |

<div style="page-break-before: always"></div>

# PART 2: DETAILED PLAN

## 0. Critical gaps (reviewer's view)
These are the questions the professor or TA will ask, and where each one gets answered.

| # | Gap | Severity | Addressed by |
|---|---|---|---|
| G1 | Track A failure is confounded with prompt and protocol design (2/50 tool runs). The TA has already raised this. | **Critical** | §2 ablation ladder |
| G2 | Single small model (Qwen3-8B, thinking off for main runs). We cannot tell whether the failures are "LLMs" or "this 8B model". | **Critical** | §2, §3 add Claude Sonnet 5.5 |
| G3 | No untouched real-data holdout: all 38 Tübingen labels were opened, and the docs say "no untouched eligible holdout remained". | **Critical** | §3 Sachs |
| G4 | Tübingen labels are not intervention-verified. | High | §3 Sachs has intervention-backed edges |
| G5 | In E4 the LLM copied ANM on 38/38, so the LLM added **zero** value over ANM-only. The report must say this plainly and test one fix (warning or thinking). | High | §3 condition E4w (P1) |
| G6 | Track A covers essentially 3 answerable templates ("increase?", "path?", "reverse effect?") with near-identical wording, so it cannot speak to robustness to how a question is phrased. | High | §2 paraphrased holdout |
| G7 | The professor's point that "given a DAG, X→Y is reasonable" is not rebutted. Our Track A questions ask about the *sign or size* of an effect, which a graph alone cannot determine (see the witness). This must be said in one sentence with the drug example. | Medium | §5 report |
| G8 | Small samples: every interval includes 0. Claims must stay descriptive. Do not write "improves" without a CI that excludes 0. | Medium | §5 report wording |
| G9 | Repo hygiene: two READMEs (`README.md`, `readme_new.md`); work lives on a `codex/...` branch; the report draft `report/CausalBridge-final.md` is jargon-heavy and dated Nov 20. | Medium | §6 |
| G10 | The checker validates citations, not causal truth. We could add an answer-form check (a "does X increase Y?" question must receive a sign answer). This is cheap and fixes the G006_sign_complete failure class. | Medium | §2 (P1) |

## 1. Freeze the protocol (Tue Dec 8, before any run). Owner: Arunima (writes it); all five sign off in the group chat
**New file:** `docs/research/final-protocol.md`, committed **before** any run. It must contain:
- **Track A hypotheses:**
  - HA1: fixing the interface (prompt v2 + abstaining after the tool) raises correct-answer yield on answerable holdout questions versus prompt v1.
  - HA2: a stronger model raises yield further.
  - Safety constraint: at most 1 released answer on unanswerable questions per condition.
- **Track B hypotheses:**
  - HB1: on Sachs, E4 (with ANM) does not lower wrong-answer yield versus E3.
  - HB2: Claude Sonnet 5.5 departs from ANM's arrow more often than the 8B model.
  - HB3 (P1): the warning condition E4w lowers wrong-answer yield versus E4.
- **Primary metrics** (already defined in the midterm, so do not invent new ones): correct-answer yield, wrong-answer yield, coverage, selective risk (wrong answers ÷ answers given), and abstention on unanswerable questions. Execution errors are counted separately.
- **Stronger model:** Claude Sonnet 5.5, model ID `claude-sonnet-5-5`, Anthropic API, fixed **before** any run (the midterm promised a model chosen in advance).
- **Fixed settings:** 8B: temperature 0, seed 261. Claude accepts no temperature or seed, so each Claude configuration runs **2–3 times** and we report the spread; thinking off/on as listed; token budgets (Track A 8192/1024, raised to 4096 output tokens when thinking is on); ANM config = the existing 512-row config with threshold 0.001, **unchanged**.
- **Dev/test rule:** G001–G010 and all Tübingen pairs are development only. Prompt v2 may be tuned on G001–G010 and nothing else.
- **Required SHA-256 hashes:** the holdout cases file, the oracle file, and the Sachs roster/label file.

## 2. Track A: "Is it prompting?" (the core new result)

### 2a. Fresh holdout. Owner: **Arunima**
- **File:** `src/causalbridge/benchmark/holdout.py` (new). It reuses `generator.py` and `witness.py`.
- **Output:** `data/holdout/track_a_holdout.jsonl` + `data/oracle/track_a_holdout_oracle.jsonl`, with the oracle kept separate. Run the leakage check already used for the pilot.
- **Spec:**
  - 20 new graph groups (G011–G030) with new seeds, about 100 questions with a similar answerable/unanswerable mix.
  - **3 paraphrases per question type.** Examples: "If we set X to 1 instead of 0, does Y become more likely?"; "Would forcing X on raise the chance of Y?"; "Can X influence Y through some chain of causes?"
  - **5 named-variable cases** (smoking→tar→cancer; drug/severity/recovery). These give the report its plain-language examples.
- **Tests:** add `tests/test_holdout.py` covering reproducibility, oracle separation, and answerability labels.

### 2b. Interface fixes. Owner: **Vaishak**. All v1 behaviour stays available behind a flag.
- `src/causalbridge/llm/parser.py`: add `PROMPT_VERSION="2.0"` with v1 kept alongside (e.g., `PROMPTS = {"1.0": ..., "2.0": ...}`).
  - `query_messages` v2: a one-line definition and one example per question type. Example: "*Does increasing X increase Y?* → effect_direction, from 0 to 1." Explicitly contrast effect_direction (sign), effect_magnitude (number), and intervention_probability (a single P(Y=1|do(X=x))).
  - `plan_messages` v2: include the question_type → tool table from `CANONICAL_OPERATION`, and remove the "null until the tool has run / abstain" wording that the model misread.
  - Use G001–G010 only to check the prompts. **Do not look at holdout outputs while editing.**
- `src/causalbridge/pipeline.py`: add `abstain_stage: Literal["plan","after_check"]`. With `after_check`, a plan-level abstention is recorded but the tool still runs when its preconditions hold, and the model decides after seeing the result. An abstention for missing evidence still comes from `check_preconditions`, so unanswerable questions remain protected.
- `src/causalbridge/llm/tool_planner.py`: `canonical_proposal()`, used with `tool_selection="canonical"`, which picks the tool from `CANONICAL_OPERATION`. This is an ablation rung: the LLM only parses the question, and code plans the tool call.
- `src/causalbridge/verifier/contracts.py` (P1, G10): reject a final answer whose *form* does not match the question's form. For example, a numeric probability returned for a direction question is rejected. Use the type the parser assigned to the original question.
- `src/causalbridge/cli.py`: add flags `--prompt-version`, `--abstain-stage`, `--tool-selection canonical`, `--gold-queries` (oracle query, which already exists via `run(query=...)` as `public_query_spec`).
- **New Claude client** (built): `src/causalbridge/llm/anthropic_client.py`, a new file next to the Ollama client. It calls Claude Sonnet 5.5 through the official `anthropic` SDK with the same JSON schema the pipeline already sends (as structured output). Thinking is off by default (`between_tools`) or adaptive for R5. No temperature or seed is sent, because Claude rejects them. Credentials come from `ant auth login` or `ANTHROPIC_API_KEY` and are **never saved or committed**. Truncated, refused or empty replies fail exactly as they do for Ollama. Any `--config` with `"endpoint": "anthropic_messages"` uses Claude; every other config still uses Ollama. (A generic OpenAI-compatible client, `api_client.py`, is also included but is not used for the report.) Install with `pip install -e '.[claude]'`.
- **New configs:** `configs/track-a-v2-{8b,8b-think}.json` (Qwen3-8B) and `configs/track-a-v2-api.json` / `track-a-v2-api-think.json` (Claude Sonnet 5.5, thinking off / adaptive).
- **New scripts:** `scripts/run_track_a_ladder.sh` (runs R0–R5, O1, O2) and `scripts/analyze_track_a_ablation.py` (still to write).
- **Status (Dec 7):** prompt v2, `abstain_stage`, `tool_selection`, CLI flags, configs, ladder script and tests are built and included as `next-steps-plan/Track_A_v2_code.patch` (not yet applied to the code). The Claude client is built and included in the same patch (all 1,273 tests pass with the patch applied). The answer-form check in `contracts.py` is not done yet.

### 2c. Ablation ladder on the holdout. Runs: **Vaishak**. Analysis: **Arunima**
Each rung changes one thing, so each difference has a clear cause. **Core rungs (must run): R0, R2, O1, R4.** R1, R3, O2 and R5 are extras, run only if time allows.

| Rung | Prompt | Abstain | Model / think | What the step from the previous rung isolates |
|---|---|---|---|---|
| **R0** | v1 | plan | 8B / off | Replicates the original setup on fresh questions |
| R1 | v2 | plan | 8B / off | Effect of the prompt wording alone |
| **R2** | v2 | after_check | 8B / off | Effect of the abstention protocol (together with R1) |
| R3 | v2 | after_check | 8B / **on** | Effect of reasoning (thinking) |
| **R4** | v2 | after_check | **Claude Sonnet 5.5** / off | Effect of a stronger model |
| R5 | v2 | after_check | Claude Sonnet 5.5 / adaptive | Best configuration |
| **O1** | **gold query** given | after_check | 8B / off | Upper bound if question parsing were perfect |
| O2 | v2 parse + **code chooses tool** | after_check | 8B / off | Shows whether the remaining errors come from parsing or from planning |

- **Cost:** 8B ≈ 11 s per question, so about 20 min per rung for 100 questions. Claude is about 150 calls per rung, roughly $2–3 per rung per repeat on Sonnet 5.5 ($2 / $10 per million input/output tokens); measure it on a 5-question smoke run first. **Run R0, R2 and O1 on DSMLP on Wednesday morning while R4 (2–3 repeats) runs on the API.**
- **Deliverables:**
  - **Table A** (one row per rung): correct yield on answerable, wrong releases, abstention on unanswerable, execution errors, and the tool-ran rate.
  - **Figure A**: a stacked bar per rung.
  - Optionally, rerun R2 on the old G001–G010 to show the fix on the original set, labelled **"dev, not evidence"**.

**How to score it honestly:**
- **Same wording vs reworded.** The v2 prompt's examples have the same shape as the original question templates. Report scores on same-template questions and on reworded questions separately; the reworded score is the real test.
- **Say where abstentions come from.** With `after_check`, correct abstentions on unanswerable questions come from the code's evidence check, not the model. Report this split, so it is clear the LLM's job is to read the question and report the tool's answer.
- **Small numbers.** About 100 questions (≈60 answerable): compare rungs question by question on the same items (paired counts), and write "suggests", not "improves", unless the interval excludes 0.

**How to report either outcome:**
- If R2/R5 fixes Track A: "The original failure was mainly an interface failure. A tool is only as reliable as the contract between the model and the tool." This is still a responsible-AI finding.
- If it does not: "Even with a corrected interface and a much larger model from the same family, ..."

**Either way, this subsection answers the TA's question directly and turns a 1/29 result into a mechanism-level result.**

## 3. Track B: new dataset + stronger model

### 3a. Sachs roster. Owner: **Faizah**
- **Data:** the observational CD3/CD28 condition (853 rows, 11 proteins). Use the public file, record its source URL, and hash it. Do **not** mix in the interventional conditions.
- **Labels:** directed edges in the Sachs et al. (2005) consensus network that connect a pair directly **and are confirmed by the paper's interventions**. Exclude disputed edges and reported feedback or two-way pairs. That leaves about 15–17 pairs. Document every inclusion and exclusion in `data/sachs/README.md`.
- **Files:** `src/causalbridge/discovery/sachs.py` (loader, mirroring `loader.py`); `data/sachs/roster.json` (frozen, hashed); a short eligibility note.
- **Must flag in the report:**
  - **Memorization risk.** The Sachs network is well known, so E1 (names only) may simply recall it. E2 (anonymous data) controls for this, and the E1-vs-E2 gap becomes a finding.
  - **Model mismatch.** Protein levels are heavily skewed, and signalling has feedback loops, both of which break ANM's assumptions. Expect ANM to do only modestly and say so; that is consistent with Diagnostic 1.

### 3b. Frozen ANM on Sachs. Owner: **Anish**
- Run `causalbridge anm-run` with the existing frozen config (no retuning) on every roster pair, and save the request and result artifacts.
- Pre-register the noise-spread check you already prototyped (`evaluation/anm_real_noise.py`). Report how many Sachs pairs violate the equal-noise assumption, and whether ANM is more often wrong on those pairs. Use descriptive counts only. This links Diagnostic 1 to new real data.
- **Output:** `artifacts/final-delivery/sachs/anm/`.

### 3c. Packages and runs. Owner: **Kris** (packages and runner), **Vaishak** (live model runs)
- Build E1–E4 for Sachs pairs with `discovery/evidence.py` / `study.py`. Use the same orientation rules and row display.
- Run E1–E4 × S0 (S1/S2 only if time) on **8B think-off and Claude Sonnet 5.5 thinking off** (8B think-on only if time). That is about 17 × 4 × 2 ≈ 136 calls, which is cheap.
- **P1:** an `E4w` arm (ANM + "check the assumption" warning), using the exact wording from the cue study v3.
- **P1 fixes** (only if they land before the Wednesday runs, and noted as protocol changes):
  - `llm/predictor.py`: stop requiring the model to copy `package_digest`; inject it in code (D1016).
  - `verifier/checks.py`: declare the display precision and citation tolerance (D1018).
- **Script:** generalize `scripts/run_final_track_b_38.py` → `scripts/run_track_b_holdout.py --dataset sachs --config ...`.
- **Output:** `artifacts/final-delivery/sachs/`.

### 3d. Scoring. Owner: **Faizah**
- **Table B:** Tübingen 38 (existing results) next to Sachs, with rows E1/E2/E3/E4(/E4w) and columns correct/wrong/abstain/failed, for each model.
- **Also report:**
  - The LLM–ANM agreement rate for each model. This is the "does the LLM add anything beyond ANM?" number.
  - An ANM-only baseline row.
- Sachs pairs have no source weights, so give unweighted counts and bootstrap over pairs, labelled exploratory.

## 4. Diagnostics carried forward. Owners: **Anish** (D1, D2), **Vaishak** (D3)
- No new experiments are needed.
- Cut the three diagnostics into ~0.5 page with one compact figure.
- Add the Sachs noise-spread result from 3b to D1 as its real-data link.

## 5. The report (4 pages + references). Lead editor: **Arunima**
- **Base:** the midterm Overleaf/LaTeX (`CausalBridge_Midterm_Latest_Complete_Overleaf.zip` on Drive, acmart). Do **not** start from `report/CausalBridge-final.md`. That file is dense, jargon-heavy, and out of date.
- **Section owners:**

| § | Content | Length | Writer | Reviewer |
|---|---|---|---|---|
| 1 | Intro: motivation, the drug example, **trust claim**, responses to the professor's points (scope, "DAG ⇒ X→Y") | 0.6 p | Kris | Vaishak |
| 2 | System + setup in plain words; Fig: two-track pipeline | 0.4 p | Kris | Arunima |
| 3 | Track A: witness example, original result, **"Was it the prompt?"** ablation (Table A, Fig A) | 1.0 p | Arunima (+Vaishak for methods) | Anish |
| 4 | Track B: Tübingen + **Sachs** + model comparison (Table B) | 0.9 p | Faizah | Kris |
| 5 | Why answers go wrong: D1–D3 + Sachs noise check | 0.6 p | Anish (+Vaishak D3) | Faizah |
| 6 | Limitations / failure boundary / **deployment implication** / conclusion with 3 takeaways | 0.5 p | Vaishak | Arunima |
| — | Reproducibility paragraph + AI-assistance disclosure | 4 lines | Kris | all |

- **Writing rules** (from the professor's and team's feedback in the ChatGPT thread):
  - Every technical term is defined once on first use, then used consistently.
  - In the prose, write E2/E3/E4 as "data only / names + data / + statistical hint". The labels appear only in tables.
  - No case IDs (D1042, G006_...) and no file names in the text. Case IDs may appear in figure captions only.
  - One concrete example per section.
  - **One** repo link, to the final tag.
  - The words "improves" and "reliable" appear only when backed by an interval that excludes 0. Otherwise write "in our sample".
  - The conclusion states the takeaways in sentences, with no separate takeaways section.
  - The same claims, numbers, and terms appear in the abstract, results, and conclusion. Arunima checks this in the final read.
- **The final trust claim** (fill in after the results freeze):
  > "With [our best interface] and [model], a tool-using LLM answers __% of answerable known-graph questions correctly while releasing __ answers on unanswerable ones. On unseen real data, adding a statistical direction hint [does / does not] reduce wrong answers, and the model [still copies / sometimes overrides] the hint. Citation checks confirm what was cited, not whether it is true."

## 6. Reproducibility package. Owner: **Kris**; final check **Vaishak**
- Merge the consolidation branch into `main` via a PR. Delete or fold `readme_new.md` into `README.md`. Tag `v1.0-final`. The report links only to the tag.
- **README "Reproduce in 3 commands":**
  1. `uv sync`
  2. `bash scripts/verify-final.sh` (replays saved results, no model calls)
  3. One command per new experiment (live runs: Ollama for the 8B, `ant auth login` or `ANTHROPIC_API_KEY` for Claude)
- Make `scripts/verify-final.sh` also check the hashes of the holdout, the Sachs roster, and the new artifacts. CI (`.github/workflows/ci.yml`) must pass.
- Commit raw outputs (gzipped, as was done for Track A traces) along with their configs, the model digests reported by `ollama show`, and Claude's model ID and run date. Note in the README that Claude runs cannot be made repeatable (no temperature or seed), so a fresh rerun may not match exactly; the saved outputs are the record.

## 7. Risks and fallbacks
| Risk | Fallback |
|---|---|
| Claude unavailable, rate-limited, or a schema rejected by structured output | The SDK retries rate limits; set `"structured_output": "none"` to rely on the prompt plus our own schema check. If no Claude run works by Wed noon, report 8B think-on as the "stronger reasoning" arm and say so plainly. |
| API key or cost | One person signs in (`ant auth login`) or uses their own key (never committed). Total Claude cost for the report should be about $20–40; set a spending cap in the Claude Console. |
| Sachs pair extraction is contentious | Use only pairs with direct edges and sources everyone agrees on. Fewer pairs is acceptable; report the exact number. |
| The v2 prompt still fails | That is still a result. The O1/O2 rungs show which stage fails. |
| A run is still going at the results freeze | Leave it out. Never put partial runs in the tables. |
| Page overflow | Cut D2/D3 detail first, then trim the related work. Keep Table A, Table B, and the witness example. |

## 8. Open decisions for the team today
1. Whose Claude account runs R4/R5 and Track B, and is DSMLP booked for the 8B runs? (Vaishak + Arunima, by Tue Dec 8 noon)
2. Due **Fri Dec 11, end of day**; we aim to finish Thu Dec 10 night. Still check whether an appendix is allowed beyond 4 pages. (Arunima)
3. Is P1 (the E4w warning arm and checker fixes) in scope? Default: **no**, unless the core runs finish by Wednesday noon.
