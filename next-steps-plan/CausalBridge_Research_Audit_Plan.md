# CausalBridge — Audit and Research Plan for the Four Next-Phase Directions

*Prepared Dec 7 for the team. Responds to section 8 of the next-phase brief. Report due Fri Dec 11 EOD; team target is done by Thu Dec 10 night.*

**How to read this.**
- Part 1 is the short version: what to do before the report, and what to leave for later.
- Part 2 goes through the four directions one at a time. Each answers the brief's ten questions.
- Part 3 flags the brief's suggestions that repeat existing work, clash with how the code is built, or are scientifically risky.
- Part 4 lists the milestones, with the conditions that must hold before each one starts ("gates").

All counts come from the repo's experiment registry, evidence ledger and review files. If something is planned but not yet run, it says so.

**Three kinds of experiment, used throughout:**
- **Diagnostic** experiments find out *where* things break.
- **Development** experiments compare candidate fixes, using cases we have already looked at.
- **Confirmatory** experiments test the chosen fix on cases nobody has looked at, with rules fixed in advance.

---

## Part 1 — One-page summary

**The biggest constraint: we have no untouched test data.** The 17-pair pilot and the 38-pair Tübingen panel have both been opened. The dataset roster (108 entries) has *zero* unopened eligible Tübingen pairs left. So nothing we tune on those pairs can be confirmed on them. Any confirmation needs:
- new Track A questions generated with new random seeds (our generator already supports this), and/or
- new Track B data: fresh synthetic pairs, or a new real dataset.

**What fits before Dec 10.** Three of the four directions can produce a real, honest result by then. The fourth (ANM reliability) can only get an offline analysis.

| Direction | Before the report (Dec 7–10) | After the course |
|---|---|---|
| 1. Track A tool use | (a) Sort all 50 saved traces into failure types, offline. (b) Run the ladder R0 / R2 / O1 / R4 to split the blame between interpretation and planning. (c) Re-test the best setup on **newly generated** questions. | Corrective-feedback retries; paraphrased wording; more graph families |
| 2. ANM reliability | Offline only: risk–coverage curves on the saved 17 + 38 decisions. Report clearly that the margin is not a probability. | Adequacy rules frozen on synthetic data, then tested on a new real dataset |
| 3. Models and datasets | Claude Sonnet 5.5 on Track A (rung R4). Optionally, run the **prepared** 96-call synthetic cue study on Qwen3-8B. | Full cross-model Track B; new real dataset (Sachs, with caveats) |
| 4. Verification | The question check (Fix 3) is built; replayed on the saved traces it stops G006 and blocks nothing correct (in-sample). Score it on the reworded holdout. | Levels 3–5 (logic, statistical adequacy, sufficiency) for Track B |

**Stronger model: Claude Sonnet 5.5** (`claude-sonnet-5-5`), confirmed by the team; the Claude client is built. Two caveats:
- The Qwen3-8B baseline must stay *exactly* the same model as before, so its comparisons hold. One last DSMLP session (small GPU class) covers R0, R2 and O1.
- Hosted Claude models don't let us set temperature, so we can't make runs repeatable that way. Every hosted configuration needs 2–3 repeats, and we report the spread.

**Rough cost:**
- Track A: about 150 calls per rung on 50 questions. On Sonnet 5.5 that is about $2–3 per rung per repeat.
- Everything planned for the report should come to roughly **$20–40** of API spend, plus about 4–6 GPU-hours on DSMLP.
- These are estimates. Measure the cost of a 5-question smoke run before the full run.

<div style="page-break-before: always"></div>

## Part 2 — Direction-by-direction audit

### Direction 1 — Causal tool use in Track A

1. **Already implemented**
   - Team code:
     - The pipeline: parse → plan → operation check → precondition check → tool → interpret → verify.
     - The rule that maps each question type to its one correct operation.
     - The graph tools, the intervention tool and the exact-insufficiency witness.
   - My v2 patch (on branch `final-report-next-steps`, **not** merged into team code):
     - Prompt v2.0.
     - Logging of the stage where the model abstained.
     - Oracle rungs: O1 hands the model the correct query type; O2 hands it the correct tool.
     - The Claude Sonnet 5.5 client and the ladder script.
     - **Fix 3, the question check** (built Dec 7): compares the LLM's parsed query with the original question wording.
     - 1302 tests pass with the patch applied.
2. **Already tested**
   - One live run: Qwen3-8B, thinking off, 50 questions (29 answerable, 21 unanswerable).
   - Results:
     - 1 correct and 1 wrong release.
     - 20 explicit abstentions on answerable questions.
     - 4 wrong operations withheld by the verifier.
     - 3 planning errors.
     - The query type was right in only 9 of 50.
   - Unanswerable questions were all handled correctly: 19 abstentions and 2 withheld.
   - Thinking mode has **not** been tested on Track A.
3. **What the evidence supports**
   - The weak point is *before* the tool runs: understanding the question and planning. The math itself is fine.
   - **Two separate problems.** Most lost answers come from prompting and protocol (abstaining before the tool). The dangerous one is interpretation: **every later stage trusts the LLM's reading of the question**, and nothing compared it with the question itself. A misreading therefore turns into a confident wrong answer that passes the checker.
   - The tool ran on only 2 of 50 questions. The intervention tool's numbers are correct for the inputs it receives (validated at level V4 for the witness).
   - **Example of a "correct" calculation that answers the wrong question** (G006_sign_complete):
     - The user asks: "Does setting X to 1 increase Y?"
     - The model computes P(Y=1 | do(X=1)), one number.
     - The tool computes it correctly, and the checker passes it, because the checker compares the operation against the model's *own* reading of the question.
     - Answering the question actually needs a comparison: do(X=1) versus do(X=0).
   - A better prompt can make misreadings rarer, but cannot catch the ones that remain. That needs an independent check against the question's wording (Fix 3).
   - **Fix 3 replay on the 50 saved traces:** it flags exactly the 41 parses whose type disagrees with the oracle, stops the one wrong release (G006) and blocks no correct answer. This is **in-sample**: the rules were written from these templated wordings.
4. **Still unresolved**
   - How the failures split between misreading, wrong planning and needless abstention. We have only the overall count (23 of 29 answerable never reached a tool).
   - Whether a stronger model or thinking mode helps.
   - Whether any fix holds up on new wording and new graphs. For Fix 3 especially: does it still read reworded questions, and how often does it say "unrecognized"?
5. **Prepared but not run.** The ladder (R0, R2, O1, R4, plus extras R1, R3, O2, R5) is built and tested, with no live results yet.
6. **Most useful diagnostics**
   - (i) **Offline, free:** hand-sort the 48 non-correct traces into: misread question / right reading but wrong operation / wrongly said "not answerable" / malformed output.
   - (ii) **Rung O1 vs R2:** how much is gained by giving the model the right query type? A large jump means misreading is the main problem.
   - (iii) **Rung O2:** what is left once both reading and tool choice are given? That remaining gap is answer-writing.
7. **Changes that are justified now**
   - Fix 3, the question check against the *original question wording* (**now built**). "Increase/decrease" questions must get a direction from two interventions; "what is the effect" a size; "probability/chance" one intervention's probability; and the cause must be the variable the question changes. Every rung records it, so it can be scored with and without enforcement at no extra cost.
   - Clearer descriptions of each operation, already in prompt v2.
   - **Wait on corrective retries** until the diagnostics show which errors a retry could actually fix. See Part 3, flags F1 and F2.
8. **Data, models and compute**
   - The existing 50 questions, for development only.
   - A **new held-out set**: about 10 new graph groups (≈50 questions) from the generator with unused seeds, frozen before the final run.
   - Qwen3-8B on DSMLP for R0, R2 and O1.
   - Claude Sonnet 5.5 for R4, with 2–3 repeats.
9. **How to evaluate**
   - Compare question by question against R0, and report separately:
     - correct releases;
     - wrong releases;
     - needless abstentions;
     - correct abstentions on unanswerable questions;
     - releases the checker withheld;
     - planning errors;
     - query-type accuracy;
     - operation accuracy.
   - Group the bootstrap by graph group: graph groups are the independent units, not questions.
10. **Success, failure, inconclusive.** Decide these *before* running.
    - **Success:** on the held-out set, more correct releases on answerable questions than R0, **no more** wrong releases, and at most 1 release on unanswerable questions.
    - **Failure:** more wrong releases, or answers released on unanswerable questions.
    - **Inconclusive:** a difference of 2 questions or fewer, or a graph-group interval that includes zero.

### Direction 2 — How reliable is the statistical evidence (ANM)?

1. **Already implemented**
   - ANM in both directions (kernel ridge regression plus an independence test), with a margin threshold of 0.001.
   - Code for the adequacy, residual-spread, mean-robustness, mechanism and policy-replay studies.
2. **Already tested**
   - Synthetic: 128-row panel 20 / 8 / 4 (correct / wrong / abstain); 512-row panel 26 / 0 / 6.
   - Real 38 pairs: 13 / 13 / 12.
   - Audit of 55 decisions: 0 decisions changed.
   - Mechanism study: noise that depends on the cause flips ANM (2 / 17 / 5 vs 24 / 0 / 0).
   - Replay of withholding rules (results in the brief's table).
3. **What the evidence supports**
   - ANM works when its assumption holds: the noise is independent of the cause.
   - It fails predictably when the noise depends on the cause.
   - On real pairs it is about a coin flip on the cases where it commits.
   - Withholding rules swap wrong answers for lost correct ones. **No rule is validated.**
   - The "unique non-rejected, block" rule (9 / 1 / 28) does not hold up:
     - on the pilot it scored 2 / 5 / 10;
     - it is a row-order heuristic;
     - weighting by source group swings it a lot.
4. **Still unresolved**
   - Any rule that improves the risk–coverage trade-off on *unseen* data.
   - Whether the margin carries any confidence information at all.
   - What causes the errors on real pairs. The spread flags show up on both correct and wrong cases.
5. **Prepared but not run.** None for ANM. Every listed ANM study is complete and exploratory.
6. **Most useful diagnostics**
   - (i) **Offline:** a risk–coverage curve over margin size on the saved 17 + 38 decisions. Does a bigger margin go with fewer errors?
   - (ii) A **fresh synthetic panel** with assumptions held vs. broken, to *freeze* a rule before trying it on real data.
   - (iii) A **second method** (for example RECI or IGCI) on the same pairs, to see whether disagreement between methods flags errors.
7. **Changes that are justified now**
   - Wording only: present the margin as "method preference", never as confidence.
   - Show the adequacy test results next to it (independence rejected or not, in each direction).
   - **No new withholding rule** in the deployed pipeline until it passes a confirmatory test (flag F5).
8. **Data and compute**
   - CPU only, no LLM calls.
   - A fresh synthetic panel of about 48 base worlds takes minutes to hours on a laptop.
   - A new real dataset is needed for confirmation (see Direction 3).
9. **How to evaluate.** Risk–coverage curves, correct yield, wrong yield, released accuracy, correct answers lost, and stability across source groups. Pick the operating point *before* the confirmatory data is opened.
10. **Success, failure, inconclusive**
    - **Success:** on new data, accuracy on released answers is clearly above ANM-as-is, *at a coverage fixed in advance* (for example ≥ 40%).
    - **Failure:** a gain that only appears on the opened pairs.
    - **Inconclusive:** too few independent source groups to tell.

### Direction 3 — Across models and datasets

1. **Already implemented**
   - Evidence packages E1–E4.
   - Runner with stages S0/S1/S2.
   - The v3 cue-study runner.
   - The prepared synthetic counterfactual cue study (frozen ZIP, hashes locked).
   - The Claude Sonnet 5.5 client (in my patch).
2. **Already tested**
   - Everything so far is Qwen3-8B only:
     - pilot: 136 calls;
     - integrated 38: 304 responses;
     - thinking ablation: 272 calls;
     - cue study v3: 170 calls.
3. **What the evidence supports**
   - The model copies ANM: all 26 released E4 answers match ANM.
   - Wrong cues mislead it: 17 of 17 wrong with thinking off, 11 of 17 with thinking on.
   - Warnings and thinking help partly, but cost correct answers.
   - E4 with thinking was 6 / 8 / 3 both with and without thinking.
4. **Still unresolved**
   - Whether any of this holds beyond one 8B model and one benchmark.
   - Whether a stronger model can *judge* the evidence instead of copying it.
5. **Prepared but not run.** The **synthetic counterfactual cue v1**: 24 new synthetic mechanisms, 4 arms (no cue / right cue / reversed cue / uncertain cue), 96 calls.
   - It is locked to the Qwen3-8B digest through Ollama, so it can run as-is only on DSMLP.
   - Running it on Claude would need a new protocol version (v2) frozen *before* running.
   - **It is suitable and cheap.** It is the cleanest test of cue-following on data no model has seen.
6. **Most useful diagnostics**
   - (i) Run cue v1 as-is on Qwen3-8B (96 calls).
   - (ii) The same cases on Claude Sonnet 5.5, under a new frozen v2 protocol.
   - (iii) On Track B, check memorization first: run **E1 (names only)** on Claude Sonnet 5.5. Tübingen pairs are public, so a strong model may simply know the answers from training.
7. **Changes that are justified now**
   - None to the pipeline.
   - Prompt-side resistance methods (ask the model for its own view first, show both directions' evidence) belong to development *after* the cue baselines exist.
8. **Models and data**
   - Qwen3-8B (same digest) and Claude Sonnet 5.5, a different model family. Add a second hosted model only if the budget allows.
   - Datasets:
     - fresh synthetic pairs, where we control whether the assumptions hold;
     - **Sachs (2005) protein-signalling data**, as the new real-world set.
   - Sachs caveats: it is *one* source group, the reference network is debated, and it has feedback loops and interventions. Treat it as an additional test bed, not a large independent sample.
   - Compute:
     - cue v1 ≈ 96 short calls;
     - Track B on 38 pairs ≈ 304 calls per model per repeat, about $8–15 on Sonnet 5.5 (estimate).
9. **How to evaluate**
   - Compare the same cases across models, with outcomes counted per case.
   - Report two separate scores:
     - **following:** did the answer match the cue?
     - **correctness:** did it match the true direction?
   - Use the same evidence, schema and checker everywhere. Document what can't be matched: quantization, thinking budgets, and no temperature control on Claude.
10. **Success, failure, inconclusive**
    - **Success:** the stronger model follows *wrong* cues less, *without* losing correct-cue yield.
    - **Failure:** both go down together. That means it has just become more cautious.
    - **Inconclusive:** the repeat spread is larger than the difference between models.

### Direction 4 — Stronger answer verification

1. **Already implemented**
   - **Track B checker:**
     - IDs, digests, A/B mapping and sample digests match;
     - method claims are bound to the saved ANM receipts;
     - numeric citations are correct.
     - It rejected all 56 injected faults.
   - **Track A verifier:**
     - the operation matches the rule *for the model's own parsed type*;
     - the preconditions hold.
2. **Already tested**
   - On the 38-pair E4 run, the checker removed 3 correct answers and 0 wrong ones (13 / 13 → 10 / 13).
   - On Track A, it withheld 4 wrong operations and **missed** the X→Y case.
3. **What the evidence supports**
   - It checks that citations are honest (level 1). It does not check the reasoning.
   - Passing the checker says nothing about whether the answer is correct.
4. **Still unresolved**
   - Levels 2–5: matches the question, consistent with itself, statistically adequate, enough evidence.
   - How often the strict rules wrongly block correct answers.
5. **Prepared but not run.** Fix 3 is built and replayed offline, but not yet run live or on reworded questions.
6. **Most useful diagnostics**
   - (i) Look at the 3 correct answers that were wrongly rejected. Were the rules too strict on number formats?
   - (ii) Fix 3 on all 50 saved traces: **done.** It catches G006 and blocks nothing correct (in-sample). Next: the reworded holdout.
   - (iii) Inject a set of *realistic* errors, such as a direction that contradicts its own justification, next to the natural errors.
7. **Changes that are justified now**
   - **Track A:** Fix 3 (level 2), because it checks against the original question, not the model's reading of it.
   - **Track B:** an "answer agrees with its own justification" check (level 3).
   - Level 4 should *reuse* the adequacy outputs from Direction 2, not repeat the statistics.
8. **Compute.** Almost all of it is offline replay over saved records. Only the evaluation of retries needs new calls.
9. **How to evaluate.** Run the original checker, each extension on its own, and all combined, plus a no-checker baseline. Measure:
   - errors stopped;
   - correct answers wrongly blocked;
   - coverage and accuracy of what gets released;
   - injected vs. natural errors, reported separately.
10. **Success, failure, inconclusive**
    - **Success:** it stops natural wrong answers and blocks ≤ 1 correct answer per 10 stopped.
    - **Failure:** it mostly blocks correct answers, or only catches injected errors.
    - **Inconclusive:** too few natural errors to measure.

---

## Part 3 — Flags on the brief's suggestions

| # | Suggestion in the brief | Flag | Recommendation |
|---|---|---|---|
| F1 | Corrective feedback + bounded retries (D1.4) | **Conflicts with the architecture.** The predictor is "generate once, never retry", and the tool planner refuses to silently repair a wrong choice. Also an **oracle-leak risk:** feedback must never name the correct operation or type. | Add retry as a *new, separately logged* stage. Feedback comes only from rules about the question wording (e.g. "the question asks about an increase, but you returned one probability"). Report first-try and after-retry results separately. Wait until the diagnostics show recoverable errors are common. |
| F2 | Oracle rungs for query type / operation / answerability (D1 controls) | **Partly duplicates my v2 patch** (O1 = right type, O2 = right tool). An "answerability oracle" rung does not exist yet. | Reuse O1/O2. Add an answerability rung only if O1/O2 leave needless abstentions as the main failure. |
| F3 | Larger models / thinking (D1.7, D3) | **Partly done:** thinking on Track B (didn't fix the E4 copying). Not done on Track A. **Risk:** strong models may have memorized Tübingen. | Run R1/R4 on Track A. Use E1 (names only) as the memorization check before reading anything into Track B gains. |
| F4 | Warnings about uncertainty (D3) | **Duplicate:** already in v3 ("hint + warning" arms). | Don't run again as a new idea. Use the v3 numbers as the baseline. |
| F5 | Withholding rules (D2) | **Duplicate + scientifically risky:** already replayed; any rule tuned on the opened 38 can't be confirmed on them. | Freeze rules on fresh synthetic data, then test once on new real data. |
| F6 | "Check the direction follows from the method output" (D4) | **Questionable:** on E4 the model already copies ANM. This check would reward copying and punish justified disagreement. | Rephrase as "*if* the answer cites ANM, it must agree with the citation". Allow disagreement that is stated as such. |
| F7 | A model-based verifier (D4) | **Questionable** if it is the same model: its errors would line up with the answer's errors. | Use a different model, or keep the checks deterministic. |
| F8 | Train hints out of the model / "be less susceptible" (D3) | **Questionable as a goal on its own:** ignoring *all* hints also throws away correct evidence. | Always score both sides: wrong-cue following *and* correct-cue use. |
| F9 | Conflicting methods = uncertainty (D2) | Plausible, but nobody knows how well it is calibrated. | Development only, on synthetic data first. |
| F10 | Fix 3 keyword rules (D1/D4) | **Overfitting risk, now confirmed in shape:** it scores perfectly on the templated questions it was written from (41/41 flagged). | Report its result on **reworded** questions only as evidence, plus how often it can't read the wording. |
| F11 | New real dataset = Sachs | It is one source group, the reference is debated, and the data is interventional. | Count it as one group. Report it as a case study, not as broad confirmation. |

---

## Part 4 — Milestones

| Milestone | When | Type | Depends on / gate | Deliverable | Compute |
|---|---|---|---|---|---|
| **M0** Offline audit | Dec 7–8 | Diagnostic | none | Failure types for the 48 Track A traces; risk–coverage curves for ANM on 17 + 38; Fix 3 replayed on saved traces (done: stops G006, blocks nothing correct); review of the 3 wrongly rejected answers | Laptop, $0 |
| **M1** Model + client | Dec 8 | Engineering | Sonnet 5.5 confirmed, client built; one person signs in, key never committed | Apply patch; 5-question smoke run with cost measured | < $1 |
| **M2** Track A ladder | Dec 8–9 | Diagnostic + development | M0, M1. Gate: smoke run passes; failures in planning/schema < 10% | R0, R2, O1 (8B on DSMLP); R4 × 2–3 repeats | ~4 GPU-h; ~$10 |
| **M3** Freeze the held-out set | Dec 8 (before M2 results) | Confirmatory prep | none: must be frozen **before** M2 results are seen | ~50 new questions from new seeds, hashed and committed | Laptop |
| **M4** Confirm on held-out | Dec 9 | Confirmatory | M2 picks *one* configuration; criteria fixed in advance | R0 vs the chosen configuration on the M3 set | ~2 GPU-h; ~$5–10 |
| **M5** Cue v1 (optional) | Dec 9 | Diagnostic | DSMLP access to the exact Qwen digest | 96-call cue result | ~1 GPU-h |
| **M6** Results freeze + report | Dec 9 11pm / Dec 10 | — | M0–M4 (M5 if done) | Four-page report; negative results reported | — |
| **Later** D2 rules, D3 full cross-model Track B + Sachs, D4 levels 3–5, F1 retries | After Dec 11 | Dev → confirmatory | Fresh synthetic + new real data | Separate protocols | ~$50–100 |

**Hard rules for every milestone:**
- No oracle fields are present at inference time.
- The original artifacts stay untouched.
- Every run is a new output path.
- The criteria and the chosen configuration are written down before the confirmatory run.
- Report correct, wrong, coverage and failure types separately.
- Commits are authored by Arunima only, on add-only branches.
