"""Callers run unchanged with the hosted client; saved traces never contain the key."""

import json

import httpx
import pytest

from causalbridge.discovery.schemas import DirectionEvidence, DirectionPrediction, PromptCondition
from causalbridge.llm.api_client import APIModel, APIModelConfig
from causalbridge.llm.doctor import doctor
from causalbridge.llm.predictor import PredictionExecution, predict_direction
from causalbridge.pipeline import CausalBridge, RunTrace
from causalbridge.schemas import Proposal, Query
from causalbridge.tools.reference import ReferenceBackend

SENTINEL = "sk-" + "PARITYSENTINEL" + "0123456789abcdef"  # split: not a literal key


@pytest.fixture(autouse=True)
def key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", SENTINEL)
    monkeypatch.setattr("causalbridge.llm.api_client.time.sleep", lambda seconds: None)


def api_config(**changes):
    return APIModelConfig.model_validate(
        dict(provider="openai", model="test-2026-01-01", cost_reminder_usd=None) | changes
    )


def reply(content, finish="stop"):
    return httpx.Response(
        200,
        json={
            "model": "test-2026-01-01",
            "choices": [{"finish_reason": finish, "message": {"content": content}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
        },
    )


def scripted(*responses):
    queue = list(responses)
    seen = []

    def handler(request):
        seen.append(json.loads(request.content))
        return queue.pop(0)

    return httpx.Client(transport=httpx.MockTransport(handler)), seen


def candidate(query, **changes):
    return Proposal(
        query=query, requested_operation="compute_effect", proposed_tool="compute_effect", **changes
    ).model_dump_json()


def test_track_a_pipeline_runs_unchanged(toy, query):
    client, seen = scripted(
        reply(query.model_dump_json()),
        reply(candidate(query)),
        reply(candidate(query, proposed_answer="positive")),
    )
    with client:
        trace = CausalBridge(APIModel(api_config(), client=client), ReferenceBackend()).run(toy)
    assert trace.verdict.status == "verified" and trace.verdict.answer == "positive"
    assert [c.stage for c in trace.calls] == ["parse", "plan", "interpret"]
    assert seen[0]["response_format"]["json_schema"]["schema"] == Query.model_json_schema()
    assert (trace.input_tokens, trace.output_tokens) == (30, 15)
    saved = trace.model_dump_json()
    assert SENTINEL not in saved
    restored = RunTrace.model_validate_json(saved)
    assert isinstance(restored.generation_config, APIModelConfig)
    assert restored.generation_config.provider == "openai"


def test_track_a_truncation_and_http_errors_are_recorded_without_key(toy, query):
    client, _ = scripted(
        httpx.Response(401, json={"error": {"message": f"Incorrect API key {SENTINEL}"}})
    )
    with client:
        trace = CausalBridge(APIModel(api_config(), client=client), ReferenceBackend()).run(toy)
    assert trace.verdict.reason_code == "model_error" and trace.failure_stage == "parse"
    assert "http_401" in trace.calls[0].error
    assert SENTINEL not in trace.model_dump_json()

    client, _ = scripted(reply(query.model_dump_json()), reply("{", finish="length"))
    with client:
        trace = CausalBridge(APIModel(api_config(), client=client), ReferenceBackend()).run(toy)
    assert trace.failure_stage == "plan"
    assert trace.calls[-1].generation.status == "truncated"


def test_old_ollama_traces_still_validate(toy, query):
    from test_pipeline import ScriptedModel

    from causalbridge.llm.client import ModelConfig

    model = ScriptedModel(
        query.model_dump_json(), candidate(query), candidate(query, proposed_answer="positive")
    )
    model.config = ModelConfig(model="qwen3:8b")
    trace = CausalBridge(model, ReferenceBackend()).run(toy)
    restored = RunTrace.model_validate_json(trace.model_dump_json())
    assert type(restored.generation_config) is ModelConfig


def test_track_b_predictor_runs_unchanged():
    from test_direction import evidence_payload, prediction

    evidence = DirectionEvidence.model_validate(evidence_payload("E4"))
    prompt = PromptCondition(condition_id="S0", version="runner-v1", instructions="Answer.")
    client, seen = scripted(reply(json.dumps(prediction(evidence))))
    with client:
        trace = predict_direction(evidence, prompt, APIModel(api_config(), client=client))
    assert trace.failure_stage is None
    assert trace.prediction.predicted_direction == "A_to_B"
    assert len(seen) == 1
    sent = seen[0]["response_format"]["json_schema"]["schema"]
    assert sent == DirectionPrediction.model_json_schema()
    restored = PredictionExecution.model_validate_json(trace.model_dump_json())
    assert restored.generation_config.provider == "openai"
    assert SENTINEL not in trace.model_dump_json()


def write_config(tmp_path, **changes):
    path = tmp_path / "api.json"
    path.write_text(api_config(**changes).model_dump_json(), encoding="utf-8")
    return path


def test_doctor_reports_missing_key_without_network(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("OPENAI_API_KEY")
    assert doctor(write_config(tmp_path)) == 1
    assert "OPENAI_API_KEY is not set" in capsys.readouterr().out


def test_doctor_lists_models_and_probes_without_printing_key(tmp_path, capsys):
    def handler(request):
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json={"data": [{"id": "test-2026-01-01"}]})
        return reply('{"ok": true}')

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert doctor(write_config(tmp_path), probe=True, client=client) == 0
    out = capsys.readouterr().out
    assert "model test-2026-01-01 is available" in out and "probe:" in out
    assert SENTINEL not in out and "PARITY" not in out


def test_doctor_flags_unavailable_model(tmp_path, capsys):
    def handler(request):
        return httpx.Response(200, json={"data": [{"id": "other-model"}]})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert doctor(write_config(tmp_path), client=client) == 1
    assert "other-model" in capsys.readouterr().out
