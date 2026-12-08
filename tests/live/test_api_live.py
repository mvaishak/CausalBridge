"""Opt-in live smoke tests: real hosted-API calls, a few cents at most.

Run:  CAUSALBRIDGE_LIVE=1 uv run --env-file .env --extra anm pytest -m live tests/live -v
Needs configs/api-openai.json and/or configs/api-xai.json (copied from the examples with a
pinned model and prices). Checks plumbing only (schema accepted, output parses, no key in
saved output); it does not judge answer correctness. Never runs in CI.
"""

import json
import os
from pathlib import Path

import pytest

from causalbridge.llm.api_client import PROVIDERS, APIModel, APIModelConfig
from causalbridge.pipeline import CausalBridge
from causalbridge.tools.reference import ReferenceBackend

ROOT = Path(__file__).parents[2]
pytestmark = pytest.mark.live


def live_model(provider):
    if os.environ.get("CAUSALBRIDGE_LIVE") != "1":
        pytest.skip("set CAUSALBRIDGE_LIVE=1 to make real API calls")
    path = ROOT / "configs" / f"api-{provider}.json"
    if not path.exists():
        pytest.skip(f"{path.name} not found; copy it from api-{provider}.example.json")
    raw = json.loads(path.read_text(encoding="utf-8"))
    key_env = raw.get("api_key_env") or PROVIDERS[raw["provider"]]["api_key_env"]
    if not os.environ.get(key_env, "").strip():
        pytest.skip(f"{key_env} not set")
    config = APIModelConfig.model_validate(raw)  # key present: a bad config is a real failure
    capped = config.model_copy(update={"max_calls": 4, "max_cost_usd": 0.10})
    return APIModel(APIModelConfig.model_validate(capped.model_dump())), os.environ[
        config.api_key_env
    ]


@pytest.mark.parametrize("provider", ["openai", "xai"])
def test_live_track_a_one_case(provider, toy):
    model, key = live_model(provider)
    trace = CausalBridge(model, ReferenceBackend()).run(toy)
    saved = trace.model_dump_json()
    assert key not in saved
    assert trace.calls, "no model call was made"
    first = trace.calls[0]
    assert first.generation is not None, f"first call failed: {first.error}"
    assert first.generation.status == "complete"
    assert first.generation.input_tokens and first.generation.output_tokens
    json.loads(first.generation.text)
    print(
        f"{provider}: verdict={trace.verdict.status}/{trace.verdict.reason_code} "
        f"model={first.generation.model} spent~${model.guard.spent_usd:.5f}"
    )


@pytest.mark.parametrize("provider", ["openai", "xai"])
def test_live_track_b_one_package(provider):
    from test_direction import evidence_payload

    from causalbridge.discovery.schemas import DirectionEvidence, PromptCondition
    from causalbridge.llm.predictor import predict_direction

    model, key = live_model(provider)
    evidence = DirectionEvidence.model_validate(evidence_payload("E3"))
    prompt = PromptCondition(condition_id="S0", version="runner-v1", instructions="Answer.")
    trace = predict_direction(evidence, prompt, model)
    assert key not in trace.model_dump_json()
    assert trace.generation is not None, trace.error
    assert trace.failure_stage in (None, "binding"), trace.error
    print(
        f"{provider}: direction={trace.prediction and trace.prediction.predicted_direction} "
        f"spent~${model.guard.spent_usd:.5f}"
    )
