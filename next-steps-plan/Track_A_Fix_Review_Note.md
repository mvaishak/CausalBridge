# Track A fix: what changed and how to run it

Code: built on top of `codex/scientific-consolidation-20261122` and included as `next-steps-plan/Track_A_v2_code.patch`; not yet applied. Apply it with `git apply next-steps-plan/Track_A_v2_code.patch`. Reviewer: Vaishak, since this code is in his area (parser, planner, pipeline).

## What changed (defaults keep the original behaviour)

| File | Change |
|---|---|
| `src/causalbridge/llm/parser.py` | Adds prompt **v2** next to the untouched v1 (`version="1.0"` is the default). v2 defines the 5 question types with one example each, keeps `adjustment_set` empty unless the question names a set, shows the question-type→tool table, and tells the planner not to abstain. |
| `src/causalbridge/pipeline.py` | `CausalBridge(..., prompt_version, abstain_stage, tool_selection)`. `abstain_stage="after_check"` ignores a planning-stage abstention: the evidence check and tool run first, then the interpretation step decides. That step sees a neutral copy of the plan; the real plan is kept in the trace. `tool_selection="canonical"` skips the plan call (rung O2). New trace fields: `abstain_stage`, `tool_selection`, `plan_abstained`. |
| `src/causalbridge/llm/tool_planner.py` | `canonical_proposal(query)` for O2. |
| `src/causalbridge/cli.py` | `--prompt-version {1.0,2.0}`, `--abstain-stage {plan,after_check}`, `--tool-selection {model,canonical}`, `--gold-queries FILE` (O1; reads only `case_id` and `query`). |
| `configs/track-a-v2-{8b,8b-think,32b,32b-think}.json` | Same settings as `final-track-a-model.json`; thinking configs use 4096 output tokens, 32B configs a 900 s timeout. |
| `scripts/run_track_a_ladder.sh` | Runs R0–R5, O1 and O2 in one go, or any subset. |
| `tests/test_track_a_v2.py` | 14 tests. One checks that v1 still produces **exactly** the messages in the archived 50-question run. |

## Checks done

- All 1,239 tests pass; 2 are skipped because the Tübingen snapshot isn't in the checkout. `ruff check` and `ruff format --check` are clean.
- Dry run on the original 50 questions with a scripted model that always gives the ideal output (no LLM involved):
  - `after_check`: **29/29 correct, 21/21 unanswerable abstained**. This holds even if the planner says "abstain" every time.
  - Original `plan` rule with a planner that always abstains: 0/29 answered.
  - All 21 correct abstentions come from the code's evidence check, not from the model.
- **Not done:** no live Ollama run. Run R2 on G001–G010 first as a smoke test (development data only, not evidence).

## Another failure found in the old traces

When parsing "Does X increase Y?", the model often filled `adjustment_set` with confounders the question never names (for example `["Z","M"]`). v2 now forbids that.

## How to run (once the holdout file exists)

```bash
scripts/run_track_a_ladder.sh data/test/track_a_holdout.jsonl data/oracle/track_a_holdout.jsonl runs/track-a-ladder R0 R1 R2 R3 O1 O2
```

Then run `R4 R5` once the 32B model is pulled (`ollama pull qwen3:32b`). The prompt is frozen once this branch is merged: no prompt edits after anyone has looked at holdout outputs.
