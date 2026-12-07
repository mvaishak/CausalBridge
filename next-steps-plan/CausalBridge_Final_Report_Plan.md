# CausalBridge: Final Report Plan (DSC 261)

*Written Sun Dec 6, 2026. Assumes the report is due Wed Dec 9. Check the exact time on Canvas today.*
*Sources: repo branch `codex/scientific-consolidation-20261122`, the saved Track A traces, the final deck and script, the submitted midterm (Drive), the "Fill me up" roles doc, both ChatGPT/Codex chats, and the course page.*

---

# PART 1: ONE-PAGE PLAN

## Where we stand
- **Course requirements for the final:** a reproducible implementation plus a report of **at most 4 pages, not counting references**. The report is worth 35%. It needs a "defensible conclusion with explicit boundaries" and full provenance: prompts, seeds, configs, and raw outputs.
- **Professor's feedback still open:** (1) the scope is too narrow, and given a DAG it is reasonable for an LLM to say X→Y; (2) use less jargon and more examples. We broadened the scope with Tübingen at the midterm. The final must also add **a dataset the model has not seen and a stronger model**, both of which the midterm promised in §5.2.
- **TA's question:** "Is Track A just bad prompting?" **The saved traces say: largely yes. We have to measure this and report it honestly.**

## What the Track A traces actually show (checked against `traces.jsonl.gz`)
| Finding | Number | What it means |
|---|---|---|
| The causal tool **actually ran** | **2 of 50** questions | We barely tested tool-assisted reasoning at all. |
| The model chose "abstain" **at the planning step, before any tool call** | **23 of 29** answerable questions | `pipeline.py` exits before execution whenever `plan.response_action=="abstain"`. The plan prompt also says "use null for proposed_answer until the tool has run", which the model treats as a reason to abstain. |
| `compute_effect`, the tool needed for 37 of 50 questions, was requested | **0 of 50** | The planning prompt never tells the model which question type maps to which tool. That mapping exists only in code (`CANONICAL_OPERATION` in `tool_planner.py`). |
| "Does X increase Y?" was parsed as `effect_direction` | **3 of 37** | The parse prompt never defines the 5 question types and gives no examples. |
| Path questions parsed and planned correctly but then abstained anyway | **5 of 6** | Pure protocol loss. |

**Bottom line:** Track A's 1/29 result is mostly a **prompt and interface design** failure, not evidence about causal reasoning. Our current claim, "the LLM picked the wrong calculation", is true but incomplete. A strict professor will ask "why?", and we now have the answer.

## The five things we must do (priority order)
1. **Track A "is it prompting?" ablation on a fresh test set** (P0). Write a fixed prompt v2: define the question types with examples, include the type→tool mapping, and move abstention to *after* the tool runs. Run a ladder of single changes on **new graph groups with paraphrased questions** (G001–G010 becomes the dev set). Prompt v2 was designed after looking at the old results, so we must not evaluate it on them.
2. **Stronger model** (P0). Use `qwen3:32b` (same family, so the comparison isolates model size), with thinking on and off. A different-family model is optional (P2).
3. **New real-world dataset with intervention-backed labels** (P0). Use **Sachs et al. 2005 protein signalling**: 853 observational rows, 11 proteins, and a consensus network whose edges were validated by experimental interventions. This fixes two gaps at once: it is fresh data, and its labels come from experiments, which Tübingen's do not. Run the **unchanged** E1–E4 pipeline and the frozen ANM on it.
4. **Freeze a one-page protocol before running anything** (P0, tonight). Fix the hypotheses, conditions, metrics, and success thresholds, and commit them with a timestamp. This answers the repo's own warning about tuning on the test set.
5. **Rewrite the report into 4 plain-language pages** (P0). Reuse the midterm LaTeX (acmart). Add one running example per track, answer the TA's question in its own subsection, and state the trust claim and its boundary explicitly.

P1 (if time): a pre-registered "ANM + assumption warning" condition on Sachs (with thinking on it cut wrong answers 11→4 in the cue study); pass `package_digest` through code, not the model (fixes D1016); a declared citation tolerance (fixes D1018).
P2: a different-family model (e.g., `gpt-oss:20b` via Ollama); extra baselines such as RECI or IGCI.

## Who does what (same owners as before)
| Person | Previous role | Final-report job |
|---|---|---|
| **Vaishak** | LLM parser/planner/verifier, pipeline, live studies, cue study | Prompt v2 + post-tool abstention + optional deterministic planner; run **all** live jobs (8B and 32B); Track A ablation runs |
| **Arunima** | DAGs, witnesses, Track A benchmark (Track A presenter) | Fresh Track A holdout + paraphrases + named-variable examples; Track A analysis; **lead editor** of the report |
| **Anish** | Interventions engine, ANM, diagnostics (presenter) | Frozen ANM on Sachs pairs; assumption (noise-spread) check; diagnostics section |
| **Faizah** | Data roster and evaluation (Track B presenter) | Sachs roster + labels + eligibility; scoring for all new runs; Track B results section |
| **Kris** | Evidence packages, runner, checking (intro presenter) | E1–E4 packages for Sachs; Track B runner for both models; P1 binding/citation fixes; intro, related work, reproducibility README |

## Timeline (hard deadlines)
| When | Milestone |
|---|---|
| **Sun Dec 6, 11 pm** | Protocol frozen and committed. Holdout generated, oracle hashed. Sachs roster frozen. GPU/model availability confirmed. |
| **Mon Dec 7, 11 pm** | All P0 runs complete, raw outputs saved. Prompt v2 merged. |
| **Tue Dec 8, 6 pm** | **Results freeze**: no new runs after this. Tables and figures final. Full draft by 11 pm. |
| **Wed Dec 9** | Cut to 4 pages, jargon pass, `verify-final.sh` passes on a clean clone, merge to `main`, tag `v1.0-final`, submit. |

---

# PART 2: DETAILED PLAN

## 0. Critical gaps (reviewer's view)
These are the questions the professor or TA will ask, and where each one gets answered.

| # | Gap | Severity | Addressed by |
|---|---|---|---|
| G1 | Track A failure is confounded with prompt and protocol design (2/50 tool runs). The TA has already raised this. | **Critical** | §2 ablation ladder |
| G2 | Single small model (Qwen3-8B, thinking off for main runs). We cannot tell whether the failures are "LLMs" or "this 8B model". | **Critical** | §2, §3 add qwen3:32b |
| G3 | No untouched real-data holdout: all 38 Tübingen labels were opened, and the docs say "no untouched eligible holdout remained". | **Critical** | §3 Sachs |
| G4 | Tübingen labels are not intervention-verified. | High | §3 Sachs has intervention-backed edges |
| G5 | In E4 the LLM copied ANM on 38/38, so the LLM added **zero** value over ANM-only. The report must say this plainly and test one fix (warning or thinking). | High | §3 condition E4w (P1) |
| G6 | Track A covers essentially 3 answerable templates ("increase?", "path?", "reverse effect?") with near-identical wording, so it cannot speak to robustness to how a question is phrased. | High | §2 paraphrased holdout |
| G7 | The professor's point that "given a DAG, X→Y is reasonable" is not rebutted. Our Track A questions ask about the *sign or size* of an effect, which a graph alone cannot determine (see the witness). This must be said in one sentence with the drug example. | Medium | §5 report |
| G8 | Small samples: every interval includes 0. Claims must stay descriptive. Do not write "improves" without a CI that excludes 0. | Medium | §5 report wording |
| G9 | Repo hygiene: two READMEs (`README.md`, `readme_new.md`); work lives on a `codex/...` branch; the report draft `report/CausalBridge-final.md` is jargon-heavy and dated Nov 20. | Medium | §6 |
| G10 | The checker validates citations, not causal truth. We could add an answer-form check (a "does X increase Y?" question must receive a sign answer). This is cheap and fixes the G006_sign_complete failure class. | Medium | §2 (P1) |

## 1. Freeze the protocol (tonight). Owner: Arunima (writes it); all five sign off in the group chat
**New file:** `docs/research/final-protocol.md`, committed **before** any run. It must contain:
- **Track A hypotheses:**
  - HA1: fixing the interface (prompt v2 + abstaining after the tool) raises correct-answer yield on answerable holdout questions versus prompt v1.
  - HA2: a stronger model raises yield further.
  - Safety constraint: at most 1 released answer on unanswerable questions per condition.
- **Track B hypotheses:**
  - HB1: on Sachs, E4 (with ANM) does not lower wrong-answer yield versus E3.
  - HB2: the 32B model departs from ANM's arrow more often than the 8B model.
  - HB3 (P1): the warning condition E4w lowers wrong-answer yield versus E4.
- **Primary metrics** (already defined in the midterm, so do not invent new ones): correct-answer yield, wrong-answer yield, coverage, selective risk (wrong answers ÷ answers given), and abstention on unanswerable questions. Execution errors are counted separately.
- **Fixed settings:** temperature 0, seed 261; thinking off/on as listed; token budgets (Track A 8192/1024, raised to 4096 output tokens when thinking is on); ANM config = the existing 512-row config with threshold 0.001, **unchanged**.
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
- **New configs:** `configs/track-a-v2-{8b,8b-think,32b,32b-think}.json`.
- **New scripts:** `scripts/run_track_a_ladder.sh` (runs R0–R5, O1, O2) and `scripts/analyze_track_a_ablation.py` (still to write).
- **Status (Dec 7):** prompt v2, `abstain_stage`, `tool_selection`, CLI flags, configs, ladder script and tests are built but not pushed yet (saved locally as `Track_A_v2_code.patch`). The answer-form check in `contracts.py` is not done yet.

### 2c. Ablation ladder on the holdout. Runs: **Vaishak**. Analysis: **Arunima**
Each rung changes one thing, so each difference has a clear cause.

| Rung | Prompt | Abstain | Model / think | What the step from the previous rung isolates |
|---|---|---|---|---|
| R0 | v1 | plan | 8B / off | Replicates the original setup on fresh questions |
| R1 | v2 | plan | 8B / off | Effect of the prompt wording alone |
| R2 | v2 | after_check | 8B / off | Effect of the abstention protocol |
| R3 | v2 | after_check | 8B / **on** | Effect of reasoning (thinking) |
| R4 | v2 | after_check | **32B** / off | Effect of model size |
| R5 | v2 | after_check | 32B / on | Best configuration |
| O1 | **gold query** given | after_check | 8B / off | Upper bound if question parsing were perfect |
| O2 | v2 parse + **code chooses tool** | after_check | 8B / off | Shows whether the remaining errors come from parsing or from planning |

- **Cost:** 8B ≈ 11 s per question, so about 20 min per rung for 100 questions; 32B is roughly 1 hour per rung. **Start R0–R3, O1, and O2 on Monday morning, then run R4 and R5.**
- **Deliverables:**
  - **Table A** (one row per rung): correct yield on answerable, wrong releases, abstention on unanswerable, execution errors, and the tool-ran rate.
  - **Figure A**: a stacked bar per rung.
  - Optionally, rerun R2 on the old G001–G010 to show the fix on the original set, labelled **"dev, not evidence"**.

**How to report either outcome:**
- If R2/R5 fixes Track A: "The original failure was mainly an interface failure. A tool is only as reliable as the contract between the model and the tool." This is still a responsible-AI finding.
- If it does not: "Even with a corrected interface and a 4× larger model, ..."

**Either way, this subsection answers the TA's question directly and turns a 1/29 result into a mechanism-level result.**

## 3. Track B: new dataset + stronger model

### 3a. Sachs roster. Owner: **Faizah**
- **Data:** the observational CD3/CD28 condition (853 rows, 11 proteins). Use the public file, record its source URL, and hash it. Do **not** mix in the interventional conditions.
- **Labels:** directed edges in the Sachs et al. (2005) consensus network that connect a pair directly. Exclude reported feedback or two-way pairs. That leaves about 15–17 pairs. Document every inclusion and exclusion in `data/sachs/README.md`.
- **Files:** `src/causalbridge/discovery/sachs.py` (loader, mirroring `loader.py`); `data/sachs/roster.json` (frozen, hashed); a short eligibility note.
- **Must flag in the report:**
  - **Memorization risk.** The Sachs network is well known, so E1 (names only) may simply recall it. E2 (anonymous data) controls for this, and the E1-vs-E2 gap becomes a finding.
  - **Model mismatch.** Protein signalling has feedback loops and noise that may break ANM's assumptions. That is consistent with Diagnostic 1.

### 3b. Frozen ANM on Sachs. Owner: **Anish**
- Run `causalbridge anm-run` with the existing frozen config (no retuning) on every roster pair, and save the request and result artifacts.
- Pre-register the noise-spread check you already prototyped (`evaluation/anm_real_noise.py`). Report how many Sachs pairs violate the equal-noise assumption, and whether ANM is more often wrong on those pairs. Use descriptive counts only. This links Diagnostic 1 to new real data.
- **Output:** `artifacts/final-delivery/sachs/anm/`.

### 3c. Packages and runs. Owner: **Kris** (packages and runner), **Vaishak** (live model server)
- Build E1–E4 for Sachs pairs with `discovery/evidence.py` / `study.py`. Use the same orientation rules and row display.
- Run E1–E4 × S0 (S1/S2 only if time) on **8B think-off, 8B think-on, and 32B think-off**. That is about 17 × 4 × 3 ≈ 204 calls, which is cheap.
- **P1:** an `E4w` arm (ANM + "check the assumption" warning), using the exact wording from the cue study v3.
- **P1 fixes** (only if they land before the Monday runs, and noted as protocol changes):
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
  3. One command per new experiment (live runs, Ollama required)
- Make `scripts/verify-final.sh` also check the hashes of the holdout, the Sachs roster, and the new artifacts. CI (`.github/workflows/ci.yml`) must pass.
- Commit raw outputs (gzipped, as was done for Track A traces) along with their configs and the model digests reported by `ollama show`.

## 7. Risks and fallbacks
| Risk | Fallback |
|---|---|
| No GPU for 32B by Monday noon | Use `qwen3:14b`. If that fails too, report 8B think-on as the "stronger reasoning" arm and say so plainly. |
| Sachs pair extraction is contentious | Use only pairs with direct edges and sources everyone agrees on. Fewer pairs is acceptable; report the exact number. |
| The v2 prompt still fails | That is still a result. The O1/O2 rungs show which stage fails. |
| A run is still going at the results freeze | Leave it out. Never put partial runs in the tables. |
| Page overflow | Cut D2/D3 detail first, then trim the related work. Keep Table A, Table B, and the witness example. |

## 8. Open decisions for the team today
1. Which GPU or machine hosts `qwen3:32b`? (Vaishak, by 8 pm Sunday)
2. The exact due date and time, and whether an appendix is allowed beyond 4 pages. (Check Canvas; Arunima)
3. Is P1 (the E4w warning arm and checker fixes) in scope? This is decided by Monday noon, based on progress on the P0 work.
