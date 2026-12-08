# Track A fix and Claude client: what changed and how to run it

Code: built on top of `codex/scientific-consolidation-20261122` and included as `next-steps-plan/Track_A_v2_code.patch`; not yet applied. Apply it with `git apply next-steps-plan/Track_A_v2_code.patch`. Reviewer: Vaishak, since this code is in his area (parser, planner, pipeline).

## What changed (defaults keep the original behaviour)

| File | Change |
|---|---|
| `src/causalbridge/llm/parser.py` | Adds prompt **v2** next to the untouched v1 (`version="1.0"` is the default). v2 defines the 5 question types with one example each, keeps `adjustment_set` empty unless the question names a set, shows the question-type→tool table, and tells the planner not to abstain. |
| `src/causalbridge/pipeline.py` | `CausalBridge(..., prompt_version, abstain_stage, tool_selection)`. `abstain_stage="after_check"` ignores a planning-stage abstention: the evidence check and tool run first, then the interpretation step decides. That step sees a neutral copy of the plan; the real plan is kept in the trace. `tool_selection="canonical"` skips the plan call (rung O2). New trace fields: `abstain_stage`, `tool_selection`, `plan_abstained`. |
| `src/causalbridge/llm/tool_planner.py` | `canonical_proposal(query)` for O2. |
| `src/causalbridge/cli.py` | `--prompt-version {1.0,2.0}`, `--abstain-stage {plan,after_check}`, `--tool-selection {model,canonical}`, `--gold-queries FILE` (O1; reads only `case_id` and `query`). A `--config` with `"endpoint": "anthropic_messages"` uses Claude; other configs use Ollama as before. |
| `src/causalbridge/llm/anthropic_client.py` (new) | `ClaudeModel` for **Claude Sonnet 5.5** (`claude-sonnet-5-5`) through the official `anthropic` SDK (install with `pip install -e '.[claude]'`). Sends the same JSON schema as structured output; thinking off (`between_tools`) or adaptive; sends no temperature or seed, because Claude rejects them. Credentials come from `ant auth login` or `ANTHROPIC_API_KEY` and are never saved. Truncated, refused or empty replies fail like the Ollama client. `ClaudeModelConfig` extends `ModelConfig`, so traces and runners accept it unchanged. Track B scripts can use `model_from_config_file(path)`. |
| `src/causalbridge/llm/api_client.py` (new) | A generic client for any OpenAI-compatible API, plus `model_from_config_file`, which picks Ollama, Claude or this client by the config's `endpoint`. Not used for the report. |
| `configs/track-a-v2-{8b,8b-think}.json`, `configs/track-a-v2-api{,-think}.json` | 8B configs match `final-track-a-model.json` (thinking uses 4096 output tokens). The two API configs are Claude Sonnet 5.5 with thinking off (R4) and adaptive (R5, 8192 output tokens). |
| `scripts/run_track_a_ladder.sh` | Runs the core rungs (R0, R2, O1, R4) by default, or any subset of R0–R5, O1, O2. R4/R5 use the Claude configs and are skipped if no Claude credentials are found. Claude runs can't be made repeatable, so run R4/R5 2–3 times into separate folders. |
| `tests/test_track_a_v2.py`, `tests/test_api_client.py`, `tests/test_anthropic_client.py` | 14 + 19 + 15 tests. One checks that v1 still produces **exactly** the messages in the archived 50-question run; the API and Claude tests use a mock server (request format, no temperature/seed sent to Claude, key handling, failures, CLI switch, a full pipeline run). |

## Checks done

- The patch applies cleanly to `codex/scientific-consolidation-20261122`, and all 1,273 tests pass with it; 2 are skipped because the Tübingen snapshot isn't in the checkout. `ruff check` and `ruff format --check` are clean.
- Dry run on the original 50 questions with a scripted model that always gives the ideal output (no LLM involved):
  - `after_check`: **29/29 correct, 21/21 unanswerable abstained**. This holds even if the planner says "abstain" every time.
  - Original `plan` rule with a planner that always abstains: 0/29 answered.
  - All 21 correct abstentions come from the code's evidence check, not from the model.
- **Not done:** no live Ollama or API call yet. Run R2 and R4 on G001–G010 first as a smoke test (development data only, not evidence). For Claude, check that the JSON schema is accepted as structured output; if it is rejected, set `"structured_output": "none"` (the pipeline still checks the schema itself).

## Another failure found in the old traces

When parsing "Does X increase Y?", the model often filled `adjustment_set` with confounders the question never names (for example `["Z","M"]`). v2 now forbids that.

## How to run (once the holdout file exists)

```bash
ant auth login   # or: export ANTHROPIC_API_KEY=...  (never commit it)
scripts/run_track_a_ladder.sh data/test/track_a_holdout.jsonl data/oracle/track_a_holdout.jsonl runs/track-a-ladder
```

With no rung names it runs the core rungs R0, R2, O1 (local 8B) and R4 (API). Add `R1 R3 O2` or `R5` only if time allows. The prompt is frozen once this branch is merged: no prompt edits after anyone has looked at holdout outputs.
