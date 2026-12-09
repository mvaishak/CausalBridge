# Hosted API studies, December 8 2026

Moved from `docs/api-models.md`, which is the teammate setup guide. Content is unchanged
except for relative links. For key setup and running models, see
[Running hosted API models](../api-models.md).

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
[Comparison and limitations](../../artifacts/grok-replication-20261208-01/report.md) distinguish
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
