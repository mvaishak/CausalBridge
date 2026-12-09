# Running hosted API models (OpenAI, xAI/Grok)

CausalBridge can run the Track A pipeline and Track B predictor on hosted models through
`src/causalbridge/llm/api_client.py`. The repo is public: **code is shared, keys never
are.** Each teammate uses their own personal key, which only lives on their laptop.

## 1. One-time setup (each teammate)

1. Get your personal key from Kris through the password-manager share or one-time link
   (never via Slack, email, Drive or a commit).
2. Store it outside the repo. Pick one:
   - Shell profile (`~/.zshrc`): `export OPENAI_API_KEY=...` and/or `export XAI_API_KEY=...`
   - Or a repo-local `.env` file (gitignored): `cp .env.example .env`, fill it in, and add
     `--env-file .env` to `uv run` commands. The CLI and `doctor` don't read `.env` on their own.
   - If a key is also exported in your shell, check which one a run uses: don't assume
     `--env-file .env` replaces an already exported key. The Dec 8 hosted studies used an
     explicit loader for this; see [hosted API studies](research/hosted-api-studies-2026-12-08.md).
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

## 6. Completed hosted studies

Endpoint details, per-teammate reuse notes, offline replay commands and cost accounting for
the December 8 hosted cue and evidence studies (GPT-5.6 Luna, Grok 4.20 with and without
reasoning) are in [hosted API studies](research/hosted-api-studies-2026-12-08.md).
