# Running hosted API models (OpenAI, xAI/Grok)

CausalBridge can run the Track A pipeline and Track B predictor on hosted models through
`src/causalbridge/llm/api_client.py`. The repo is public: **code is shared, keys never
are.** Each teammate uses their own personal key, which only lives on their laptop.

## 1. One-time setup (each teammate)

1. Get your personal key from Kris through the password-manager share or one-time link
   (never via Slack, email, Drive or a commit).
2. Store it outside the repo. Pick one:
   - Prefer a repo-local `.env` file (gitignored): copy `.env.example` and fill it in.
   - An inherited environment variable also works. Check credential precedence before a run;
     do not assume `uv run --env-file .env` replaces an already exported shell key.
     The explicit project-key loader below overrides it for OpenAI without editing shell files.
3. Create your personal model config (gitignored):
   ```bash
   cp configs/api-openai.example.json configs/api-openai.json
   cp configs/api-xai.example.json configs/api-xai.json
   ```
   The examples ship ready to use with the team's current test models:
   `gpt-5.6-luna` (reasoning, `reasoning_effort: low`, $0.20/$1.20 per Mtok) and
   `grok-4.20-0309-non-reasoning` (pinned, temperature 0, $1.25/$2.50 per Mtok), both
   verified live on 2026-12-08. To try another model, change `model` and its prices
   (reasoning models need `"temperature": null` plus `reasoning_effort`), then rerun
   `doctor --probe`. Configs that are frozen for an experiment get their own committed
   file name.
4. Install the secret-scanning commit hook: `uvx pre-commit install`.
5. Check your setup. This spends nothing:
   ```bash
   uv run --extra anm causalbridge doctor --config configs/api-openai.json
   ```
   If every line says PASS, add `--probe` for one tiny live call (well under a cent).
   Then post "doctor OK + returned model id" in the group chat.

## 2. Running

```bash
uv run --extra anm causalbridge run --config configs/api-openai.json \
  --input data/pilot/track_a_10_groups.jsonl --benchmark-rows --output runs/<name>.jsonl
```

Any config with a `"provider"` key uses the hosted client. Configs without one still use
local Ollama, so old configs and traces are unchanged.

## 3. What the client guarantees

| Property | Behaviour |
|---|---|
| Same interface | `APIModel.generate(messages, schema) -> Generation`, the same contract as `OllamaModel`. Pipeline and predictor code is unchanged. |
| Structured output | The caller's pydantic JSON schema is sent as `response_format.json_schema`, with `strict` false by default. The repo's pydantic parsers stay the only judge of validity. |
| Failures | Truncated (`finish_reason=length`), refused, filtered or empty replies raise `GenerationFailure`, exactly as with Ollama. They are never re-sent. |
| Retries | Transport only: timeouts, connection errors and HTTP 429/5xx, at most `max_transport_retries`. Every attempt is logged in `raw_response.attempts`. |
| Provenance | `Generation.model` is the model id the API *returned*. `raw_response` holds the request and schema SHA-256, the attempts, the estimated cost and the full response body (including `system_fingerprint`). The config is saved in every trace. |
| Secrets | The key is read from `api_key_env` at send time only. Errors carry fixed codes (`http_401`, `transport_error`, …). Everything saved is passed through `redact()`. Tests check that a sentinel key never appears in saved traces. |
| Spend | Soft reminders only: the client adds up estimated cost per run and prints a reminder to stderr at 50%, 80% and 100% of `cost_reminder_usd` (default $2), then at each further multiple. `calls_reminder` (optional) reminds every N calls. Reminders never block a call or stop a run. The hard cap is each person's provider key limit. |
| Reasoning models | Set `reasoning_effort` and `"temperature": null`. The config refuses a temperature with reasoning, because those models reject it. |

**Reproducibility, honestly:** with hosted models, temperature 0 and a seed do *not*
guarantee identical outputs. Reproducible means:
- the frozen config and inputs are exact;
- saved raw responses can be re-scored exactly;
- a fresh live rerun is a re-measurement, compared within repeat-to-repeat variation.

## 4. Tests

```bash
uv run --extra anm pytest                      # offline; live tests deselected
CAUSALBRIDGE_LIVE=1 uv run --extra anm pytest -m live tests/live -v -s   # a few cents
uv run python scripts/check_no_secrets.py      # scans tracked files incl. archives
```

CI never receives keys and never makes live calls.

## 5. Key administration (Kris, account owner)

**OpenAI** (platform.openai.com):
1. Create a Project named **CausalBridge** (Settings → Projects).
2. In that project, set a monthly budget and an alert threshold. Restrict allowed models
   to the ones we use, if the console offers it for the project.
3. Create **one secret key per teammate**, named after the person (API keys → Create).
   Use the most restrictive permissions that still allow chat completions and model
   listing.
4. Copy each key once, straight into a password-manager share for that person.

**xAI** (console.x.ai):
1. Load only the credit you're willing to spend, and keep auto top-up **off**. That is
   the hard cap.
2. Create one API key per teammate, named after the person. Restrict it to the models
   and endpoints we use, if the console allows.
3. Share each one the same way.

**Ongoing:**
- Revoke a person's key the same day they leave.
- Rotate all keys at the end of the term.
- If a key ever appears anywhere public:
  1. Revoke it in the console *first*.
  2. Check usage.
  3. Issue a new key.
  4. Only then clean up the git history.

**Repo owner (Vaishak):** enable GitHub secret scanning and push protection (Settings →
Code security). Add a custom pattern for `xai-` keys.

## Completed hosted research and teammate reuse

The December 8 controlled-cue and evidence-ablation studies used **Responses**,
`https://api.openai.com/v1/responses`, `gpt-5.6-luna`, reasoning effort `low`,
strict v3 JSON schema and a 4096-token output ceiling including hidden reasoning.
They did not send temperature, seed, Ollama context size, model digest or thinking flag.
The model alias is mutable, so fresh calls aren't exact reproductions of saved outputs.

`ResponsesAdapter` accepts the legacy cue request envelope and returns a normalized
response for the unchanged v3 decoder. Its records retain the provider request, scientific output, usage and model ID.
Publication archives omit opaque encrypted reasoning blobs and record original hashes
in `publication-redactions.json`; untouched local originals remain preserved. It sends one attempt, never retries, reserves
a conservative full-token cost before sending and stops after an unknown-cost response.
This experiment-specific cap differs from `APIModel`'s existing soft reminders.
Errors are saved before parsing, with credentials redacted, and existing attempt files
can't be overwritten. Prices are the frozen study rates, not automatic current quotes.

### Arunima: Track A

Use the existing `APIModel` / `model_from_config_file` JSONModel integration with
Track A's own schema and saved `Generation` traces. The cue adapter isn't a drop-in
Track A model. Explicitly choose the project OpenAI credential before building a model:

```python
from pathlib import Path
from causalbridge.llm.responses_adapter import load_project_key
from causalbridge.llm.api_client import model_from_config_file

load_project_key(Path(".env"))  # Overrides OPENAI_API_KEY; never prints it.
model = model_from_config_file(Path("configs/api-openai.json"))
# Pass model to CausalBridge using Track A's existing pipeline and query schema.
```

The existing general client uses **chat completions**, not the study's Responses
endpoint. Configuring the same model alias and reasoning effort does not establish
endpoint, decoding or prompt equivalence. Don't silently pool those outputs with the
cue study. Preserve the endpoint, returned model identity, schema, config and input
hashes in each new Track A run. No Track A experiment was executed in this consolidation.

### Kris: unified scoring and saved replay

```bash
uv sync --frozen --dev --extra anm
uv run python -m causalbridge.evaluation.hosted_replay --output runs/hosted-replay
```

This command is offline and needs no key. It reads the two committed archive manifests,
checks compressed bytes and every snapshot member hash, reconstructs evidence from the
original E1/E2/E3 archive, checks native requests and outputs, replays the unchanged v3
decoder, verifies evaluator joins and costs, and writes `cue.json` and `ablation.json`.
It also verifies historical Qwen outputs and summary metrics. The original per-case
Qwen transitions remain in the cue bundle.

Each frozen bundle contains `plan/requests.json`, `plan/evaluator.json`, `observations.json`,
`raw/`, `records/`, `provider-native/` and source snapshots inside `run-records.tar.gz`.
Join by `trial_id` and case/condition, never file order. Keep `prediction`, `failure`,
`checker`, `gold`, `weight`, `source_group` and acquisition provenance separate.
Use the existing `outcome`, `summarize` and `paired_comparison` functions; don't coerce
v3 cue outputs into Track A operations or the earlier typed-claim schema.

The 85 cue cells include 16 pilot reuses; the 51 ablation cells include 17 reused
no-diagnostic cue cells. Do not count the shared responses twice as new calls or
independent cases. Across the two studies there are 119 unique experimental responses
and 1 successful compatibility probe. Cumulative estimated cost is $0.0430326.
The two earlier quota-rejected probes returned no generation usage; billing wasn't
independently queried. Weighted denominators retain the original weights (sum 6.081),
not a count of cases or an assumed seven equally weighted families.

Frozen executor snapshots document acquisition; they aren't new experiment commands.
Use the maintained offline replay for reproducibility. A future live study needs its
own frozen inputs, accounting and authorization rather than reusing historical caps.

## Grok repeat of the hosted experiments

The repeat uses existing `APIModel` chat completions and Arunima's profile:
`grok-4.20-0309-non-reasoning`, temperature 0, seed 261, 4096 max output tokens,
no reasoning-effort parameter and non-strict schema enforcement. Only experimental
transport retries change to 0. The local v3 decoder, schema and checker stay unchanged.

`load_project_key(Path(".env"), "XAI_API_KEY")` explicitly overrides the inherited xAI
key, leaving OpenAI credentials and shell files unchanged. The first project credential
was invalid; its rejection records contain no credential. A corrected key passed.

```bash
uv run python -m causalbridge.evaluation.grok_replay --output runs/grok-replay
```

This is offline. It verifies exact GPT input reuse, native Grok outputs, 119 unique
experimental calls, 17 within-Grok combined-input reuses and the separate probe.
Costs use provider `usage.cost_in_usd_ticks` / 10^10 after caching; the uncached
transport estimate remains the conservative budget guard.
[Comparison and limitations](../artifacts/grok-replication-20261208-01/report.md) distinguish
matched v3 results from older Qwen S0 evidence-ablation results.

## Grok default-reasoning repeat

The dated `grok-4.20-0309-reasoning` model rejects `reasoning_effort=low` with
HTTP 400 naming the unsupported parameter. Its independent v3 probe passes when
the parameter is omitted. The repeat therefore uses provider-default reasoning,
not low, while retaining temperature 0, seed 261, the same 4096-token ceiling and
non-strict provider schema. No checker or prompt adaptation is made.

This model's chat-completions usage reports visible `completion_tokens` separately
from `completion_tokens_details.reasoning_tokens`. The probe reports 765 prompt,
72 visible completion and 923 reasoning tokens, totaling 1760. `billed_output_tokens`
now normalizes that accounting for spend and `Generation.output_tokens`, while
inclusive reports (including OpenAI) are not double-counted. Native usage is retained.
The earlier non-reasoning Grok outputs reported zero reasoning tokens, so their
previous cost totals and predictions remain unchanged.

The cumulative cap was explicitly raised to $1.00 before the 119 experimental calls.
Every new call reserves its full output-token ceiling and includes reasoning in spend.
Provider `cost_in_usd_ticks` remains the source of actual reported xAI charges; the
uncached-price calculation is retained as a conservative budget estimate.

Offline replay uses the existing implementation with a reasoning flag:

```bash
uv run python -m causalbridge.evaluation.grok_replay --reasoning --output runs/grok-on-replay
```

The reasoning and non-reasoning IDs are separately named variants. This comparison
doesn't establish that their weights are identical or isolate a pure reasoning switch.
[Supported reasoning controls](https://docs.grok.com/developers/model-capabilities/text/reasoning)
and the saved rejected/successful probes establish the actual configuration used.
