"""Offline tests for the hosted OpenAI/xAI client. No network: httpx.MockTransport only."""

import json

import httpx
import pytest
from pydantic import ValidationError

from causalbridge.llm.api_client import (
    APIModel,
    APIModelConfig,
    APIRequestError,
    BudgetExceeded,
    load_model_config,
    model_from_config_file,
    redact,
)
from causalbridge.llm.client import GenerationFailure, ModelConfig, OllamaModel

SENTINEL = "sk-" + "TESTSENTINEL" + "0123456789abcdefXYZ"  # split: not a literal key
MESSAGES = [{"role": "user", "content": "Return JSON."}]
SCHEMA = {"type": "object", "properties": {"ok": {"type": "boolean"}}}


@pytest.fixture(autouse=True)
def keys_and_no_sleep(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", SENTINEL)
    monkeypatch.setenv("XAI_API_KEY", SENTINEL)
    monkeypatch.setattr("causalbridge.llm.api_client.time.sleep", lambda seconds: None)


def config(**changes):
    base = dict(
        provider="openai",
        model="test-model-2026-01-01",
        input_usd_per_mtok=1.0,
        output_usd_per_mtok=4.0,
    )
    return APIModelConfig.model_validate(base | changes)


def completion(content='{"ok": true}', finish="stop", model="test-model-2026-01-01", **message):
    return {
        "id": "chatcmpl-1",
        "model": model,
        "system_fingerprint": "fp_test",
        "choices": [
            {"index": 0, "finish_reason": finish, "message": {"content": content, **message}}
        ],
        "usage": {"prompt_tokens": 100, "completion_tokens": 20},
    }


def run(respond, cfg=None, messages=MESSAGES, schema=SCHEMA):
    seen = []

    def handler(request):
        seen.append(request)
        return respond(request) if callable(respond) else respond

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        model = APIModel(cfg or config(), client=client)
        try:
            return model.generate(messages, schema), seen, model
        except (GenerationFailure, APIRequestError) as exc:
            return exc, seen, model


@pytest.mark.parametrize(
    ("provider", "url"),
    [("openai", "https://api.openai.com/v1"), ("xai", "https://api.x.ai/v1")],
)
def test_success_payload_and_usage(provider, url):
    generation, seen, _ = run(httpx.Response(200, json=completion()), config(provider=provider))
    request = seen[0]
    body = json.loads(request.content)
    assert str(request.url) == url + "/chat/completions"
    assert request.headers["authorization"] == f"Bearer {SENTINEL}"
    assert body["response_format"]["json_schema"]["schema"] == SCHEMA
    assert body["response_format"]["json_schema"]["strict"] is False
    assert body["max_completion_tokens"] == 4096 and "max_tokens" not in body
    assert body["temperature"] == 0 and body["seed"] == 261
    assert "reasoning_effort" not in body
    assert generation.text == '{"ok": true}'
    assert (generation.input_tokens, generation.output_tokens) == (100, 20)
    raw = json.loads(generation.raw_response)
    assert raw["final"]["system_fingerprint"] == "fp_test"
    assert [a["status_code"] for a in raw["attempts"]] == [200]
    assert raw["estimated_cost_usd"] == pytest.approx((100 * 1 + 20 * 4) / 1e6)


def test_returned_model_is_recorded_not_requested():
    generation, _, _ = run(httpx.Response(200, json=completion(model="served-2026-02-02")))
    assert generation.model == "served-2026-02-02"
    assert json.loads(generation.raw_response)["requested_model"] == "test-model-2026-01-01"


def test_truncation_raises_without_resend():
    exc, seen, _ = run(httpx.Response(200, json=completion(finish="length")))
    assert isinstance(exc, GenerationFailure)
    assert exc.generation.status == "truncated"
    assert exc.generation.failure_reason == "output_token_limit"
    assert len(seen) == 1


@pytest.mark.parametrize(
    ("payload", "reason"),
    [
        (completion(content=None, refusal="I can't help"), "model_refusal"),
        (completion(finish="content_filter"), "content_filter"),
        (completion(finish="tool_calls"), "unexpected_finish_tool_calls"),
        (completion(content="  "), "missing_text_content"),
        (completion(content=None), "missing_text_content"),
        ({"model": "m", "choices": [], "usage": {}}, "missing_choices"),
    ],
)
def test_incomplete_outputs_fail_like_ollama(payload, reason):
    exc, seen, _ = run(httpx.Response(200, json=payload))
    assert isinstance(exc, GenerationFailure)
    assert exc.generation.status == "incomplete"
    assert exc.generation.failure_reason == reason
    assert len(seen) == 1


def test_malformed_json_content_is_left_to_the_parser():
    generation, _, _ = run(httpx.Response(200, json=completion(content="{not json")))
    assert generation.status == "complete" and generation.text == "{not json"


@pytest.mark.parametrize("status", [429, 500, 502, 503, 504])
def test_transport_retry_is_bounded_and_logged(status):
    responses = iter([httpx.Response(status), httpx.Response(200, json=completion())])
    generation, seen, _ = run(lambda request: next(responses))
    assert len(seen) == 2
    attempts = json.loads(generation.raw_response)["attempts"]
    assert [a["status_code"] for a in attempts] == [status, 200]


def test_retries_exhausted_raise_typed_error():
    exc, seen, _ = run(httpx.Response(503), config(max_transport_retries=1))
    assert isinstance(exc, APIRequestError) and exc.code == "http_503"
    assert len(seen) == 2


def test_connection_errors_are_retried_then_typed():
    def fail(request):
        raise httpx.ConnectError("boom", request=request)

    exc, seen, _ = run(fail, config(max_transport_retries=2))
    assert isinstance(exc, APIRequestError) and exc.code == "transport_error"
    assert len(seen) == 3


@pytest.mark.parametrize("status", [400, 401, 403, 404])
def test_client_errors_are_not_retried(status):
    exc, seen, _ = run(httpx.Response(status, json={"error": {"message": "bad request"}}))
    assert isinstance(exc, APIRequestError) and exc.code == f"http_{status}"
    assert len(seen) == 1


def test_missing_key_fails_before_network(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY")
    exc, seen, _ = run(httpx.Response(200, json=completion()))
    assert isinstance(exc, APIRequestError) and exc.code == "missing_api_key"
    assert "OPENAI_API_KEY" in str(exc) and seen == []


def test_auth_error_echoing_key_is_redacted():
    echoed = {"error": {"message": f"Incorrect API key provided: {SENTINEL}. Bearer {SENTINEL}"}}
    exc, _, model = run(httpx.Response(401, json=echoed))
    assert isinstance(exc, APIRequestError)
    for text in (str(exc), repr(exc), repr(model), model.config.model_dump_json()):
        assert SENTINEL not in text and "TESTSENTINEL" not in text


def test_raw_response_is_redacted_even_if_provider_echoes_key():
    generation, _, _ = run(httpx.Response(200, json=completion(note=f"key {SENTINEL}")))
    assert SENTINEL not in generation.model_dump_json()
    assert "[REDACTED]" in generation.raw_response


def test_redact_patterns():
    body = "abcDEF1234567890xyz"  # key-shaped strings built at runtime, not literals
    text = f"sk-proj-{body} xai-{body} Bearer tok.en-{body} plain"
    assert redact(text) == "[REDACTED] [REDACTED] [REDACTED] plain"
    assert redact("my-own-secret-value", "own-secret") == "my-[REDACTED]-value"


@pytest.mark.parametrize(
    "text",
    ["a risk-adjusted estimate", "task-dependent effect", "Bearer of bad news", "sk-short"],
)
def test_redact_leaves_ordinary_words_intact(text):
    assert redact(text) == text


def test_reasoning_effort_requires_no_temperature():
    with pytest.raises(ValidationError):
        config(reasoning_effort="low")
    cfg = config(reasoning_effort="low", temperature=None)
    _, seen, _ = run(httpx.Response(200, json=completion()), cfg)
    body = json.loads(seen[0].content)
    assert body["reasoning_effort"] == "low" and "temperature" not in body


def test_config_rejects_http_and_missing_prices():
    with pytest.raises(ValidationError):
        config(base_url="http://insecure.example/v1")
    with pytest.raises(ValidationError):
        config(input_usd_per_mtok=None)
    assert config(input_usd_per_mtok=None, max_cost_usd=None).max_cost_usd is None


def test_call_cap_stops_before_sending():
    sent = []

    def respond(request):
        sent.append(request)
        return httpx.Response(200, json=completion())

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        model = APIModel(config(max_calls=1), client=client)
        model.generate(MESSAGES, SCHEMA)
        with pytest.raises(BudgetExceeded):
            model.generate(MESSAGES, SCHEMA)
    assert len(sent) == 1 and model.guard.calls == 1


def test_cost_cap_uses_worst_case_before_sending():
    # 4096 output tokens at $4/Mtok is ~$0.016 worst case; a $0.01 cap blocks the call.
    sent = []
    with httpx.Client(transport=httpx.MockTransport(sent.append)) as client:
        with pytest.raises(BudgetExceeded):
            APIModel(config(max_cost_usd=0.01), client=client).generate(MESSAGES, SCHEMA)
    assert sent == []


def test_budget_exceeded_escapes_generic_handlers():
    assert not issubclass(BudgetExceeded, Exception)


def test_config_loader_dispatch(tmp_path):
    api = tmp_path / "api.json"
    api.write_text(
        json.dumps(dict(provider="xai", model="grok-test", max_cost_usd=None)), encoding="utf-8"
    )
    ollama = tmp_path / "ollama.json"
    ollama.write_text(ModelConfig(model="qwen3:8b").model_dump_json(), encoding="utf-8")
    assert isinstance(model_from_config_file(api), APIModel)
    assert model_from_config_file(api).config.base_url == "https://api.x.ai/v1"
    assert isinstance(model_from_config_file(ollama), OllamaModel)
    assert isinstance(load_model_config(ollama.read_text()), ModelConfig)


def test_example_configs_have_no_keys_and_require_prices():
    from pathlib import Path

    for name in ("api-openai.example.json", "api-xai.example.json"):
        text = (Path(__file__).parents[1] / "configs" / name).read_text(encoding="utf-8")
        assert "sk-" not in text and "xai-" not in text
        raw = json.loads(text)
        assert "api_key" not in raw
        with pytest.raises(ValidationError):  # forces the user to fill in prices
            APIModelConfig.model_validate(raw)
