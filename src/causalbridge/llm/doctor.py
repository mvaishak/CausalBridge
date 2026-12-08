"""``causalbridge doctor``: a teammate's five-minute check of their hosted-API setup.

Never prints any part of an API key. Without ``--probe`` it spends nothing: it reads the
config, checks the key variable is set, lists the models the key can access, and prints
a worst-case cost per call. ``--probe`` adds one tiny live structured-output call.
"""

import json
import os
from pathlib import Path

from causalbridge.discovery.schemas import DirectionPrediction
from causalbridge.llm.api_client import APIModel, APIModelConfig, APIRequestError
from causalbridge.llm.client import GenerationFailure
from causalbridge.schemas import Proposal, Query

PROBE_SCHEMA = {
    "type": "object",
    "properties": {"ok": {"type": "boolean"}},
    "required": ["ok"],
    "additionalProperties": False,
}
PROBE_MESSAGES = [
    {"role": "system", "content": "Return JSON only matching the supplied schema."},
    {"role": "user", "content": 'Reply with {"ok": true}.'},
]


def doctor(config_path: Path, *, probe: bool = False, client=None) -> int:
    def line(ok: bool | None, text: str) -> None:
        print(("PASS " if ok else "WARN " if ok is None else "FAIL ") + text)

    try:
        config = APIModelConfig.model_validate_json(Path(config_path).read_text(encoding="utf-8"))
    except Exception as exc:  # pydantic hides input values (hide_input_in_errors)
        line(False, f"config {config_path}: {exc}")
        return 1
    line(True, f"config: provider={config.provider} model={config.model} url={config.base_url}")
    if not os.environ.get(config.api_key_env, "").strip():
        line(False, f"{config.api_key_env} is not set (see docs/api-models.md)")
        return 1
    line(True, f"{config.api_key_env} is set")
    model = APIModel(config, client=client)
    failed = False
    try:
        models = model.list_models()
        if config.model in models:
            line(True, f"model {config.model} is available to this key")
        else:
            failed = True
            line(False, f"model {config.model} not in this key's {len(models)} models:")
            for name in models:
                print("       " + name)
    except APIRequestError as exc:
        line(False, f"listing models failed: {exc}")
        return 1
    for name, schema in {
        "Track A query": Query.model_json_schema(),
        "Track A proposal": Proposal.model_json_schema(),
        "Track B direction": DirectionPrediction.model_json_schema(),
    }.items():
        line(True, f"schema {name}: {len(json.dumps(schema))} chars")
    worst = model.spend.cost(4000, config.max_output_tokens)
    if config.cost_reminder_usd is None:
        line(None, "cost_reminder_usd is null: no spend reminders (key limit still applies)")
    else:
        line(
            True,
            f"spend reminder at ${config.cost_reminder_usd:.2f}/run (soft, never stops a run); "
            f"worst case ~${worst:.4f} per 4k-token call "
            f"(prices from {config.price_source or 'config'})",
        )
    if probe:
        try:
            generation = model.generate(PROBE_MESSAGES, PROBE_SCHEMA)
            ok = json.loads(generation.text).get("ok") is True
            line(
                ok,
                f"probe: returned model={generation.model} tokens in/out="
                f"{generation.input_tokens}/{generation.output_tokens} "
                f"spent~${model.spend.spent_usd:.5f}",
            )
            failed = failed or not ok
        except (APIRequestError, GenerationFailure, ValueError) as exc:
            line(False, f"probe failed: {exc}")
            failed = True
    else:
        print("INFO add --probe for one tiny live call (costs a fraction of a cent)")
    return 1 if failed else 0
