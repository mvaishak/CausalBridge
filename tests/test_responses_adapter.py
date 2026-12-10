import json

import httpx
import pytest

from causalbridge.llm.responses_adapter import ResponsesAdapter


def test_adapter_preserves_frozen_messages_and_maps_responses(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "local-test-key")
    frozen = {
        "messages": [{"role": "system", "content": "verbatim"}],
        "format": {"type": "object"},
        "options": {"num_predict": 4096},
    }
    seen = []

    def handler(request):
        seen.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "id": "resp_test",
                "model": "gpt-5.6-luna",
                "status": "completed",
                "output_text": '{"decision":"abstain"}',
                "usage": {"input_tokens": 100, "output_tokens": 20},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        adapter = ResponsesAdapter(model="gpt-5.6-luna", client=client)
        raw = adapter.generate(frozen)
    assert seen[0]["input"] == frozen["messages"]
    assert seen[0]["reasoning"] == {"effort": "low"}
    assert seen[0]["text"]["format"]["schema"] == frozen["format"]
    envelope = json.loads(raw["body"])
    assert envelope["message"]["content"] == '{"decision":"abstain"}'
    assert envelope["model"] == "gpt-5.6-luna"
    assert adapter.calls == 1 and adapter.spent_usd > 0


def test_project_key_overrides_shell_without_executing_file(tmp_path, monkeypatch):
    import os

    from causalbridge.llm.responses_adapter import load_project_key

    monkeypatch.setenv("OPENAI_API_KEY", "inherited-test")
    path = tmp_path / ".env"
    path.write_text('export OPENAI_API_KEY="project-test" # comment\nOTHER=$(touch nope)\n')
    load_project_key(path)
    assert os.environ["OPENAI_API_KEY"] == "project-test"
    assert not (tmp_path / "nope").exists()


def test_missing_project_key_never_falls_back(tmp_path, monkeypatch):
    import pytest

    from causalbridge.llm.api_client import APIRequestError
    from causalbridge.llm.responses_adapter import load_project_key

    monkeypatch.setenv("OPENAI_API_KEY", "inherited-test")
    path = tmp_path / ".env"
    path.write_text("OTHER=value\n")
    with pytest.raises(APIRequestError, match="invalid_project_key"):
        load_project_key(path)


def test_http_error_is_saved_redacted_and_not_retried(tmp_path, monkeypatch):
    import pytest

    from causalbridge.llm.api_client import APIRequestError

    secret = "sk-" + "LOCALONLYSENTINEL0123456789abcdef"
    monkeypatch.setenv("OPENAI_API_KEY", secret)
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(429, json={"error": {"message": secret}})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        model = ResponsesAdapter(model="gpt-5.6-luna", client=client, artifact_dir=tmp_path)
        with pytest.raises(APIRequestError, match="http_429") as error:
            model.generate({"messages": [], "format": {}, "options": {"num_predict": 4096}})
    saved = (tmp_path / "attempt-01.json").read_text()
    assert secret not in saved and secret not in str(error.value)
    assert "[REDACTED]" in saved and len(calls) == 1


def test_budget_prevents_request(monkeypatch):
    import pytest

    from causalbridge.llm.responses_adapter import BudgetExceeded

    monkeypatch.setenv("OPENAI_API_KEY", "test")

    def forbidden(request):
        raise AssertionError("must not send")

    with httpx.Client(transport=httpx.MockTransport(forbidden)) as client:
        model = ResponsesAdapter(model="gpt-5.6-luna", client=client, budget_usd=0.000001)
        with pytest.raises(BudgetExceeded):
            model.generate({"messages": [], "format": {}, "options": {"num_predict": 4096}})


def test_incomplete_generation_is_charged_and_preserved(tmp_path, monkeypatch):
    import pytest

    from causalbridge.llm.api_client import APIRequestError

    monkeypatch.setenv("OPENAI_API_KEY", "test")

    def handler(request):
        return httpx.Response(
            200,
            json={
                "model": "gpt-5.6-luna",
                "status": "incomplete",
                "usage": {"input_tokens": 100, "output_tokens": 4096},
                "output": [],
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        model = ResponsesAdapter(model="gpt-5.6-luna", client=client, artifact_dir=tmp_path)
        with pytest.raises(APIRequestError, match="incomplete_response"):
            model.generate({"messages": [], "format": {}, "options": {"num_predict": 4096}})
    assert model.calls == 1 and model.spent_usd > 0
    assert json.loads((tmp_path / "attempt-01.json").read_text())["http_status"] == 200


def test_unknown_usage_blocks_next_request(tmp_path, monkeypatch):
    import pytest

    from causalbridge.llm.api_client import APIRequestError
    from causalbridge.llm.responses_adapter import BudgetExceeded

    monkeypatch.setenv("OPENAI_API_KEY", "test")
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, json={"status": "completed"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        model = ResponsesAdapter(model="gpt-5.6-luna", client=client, artifact_dir=tmp_path)
        frozen = {"messages": [], "format": {}, "options": {"num_predict": 4096}}
        with pytest.raises(APIRequestError, match="invalid_response_or_usage"):
            model.generate(frozen)
        with pytest.raises(BudgetExceeded):
            model.generate(frozen)
    assert len(calls) == 1


def test_saved_attempt_cannot_be_overwritten(tmp_path, monkeypatch):
    import pytest

    from causalbridge.llm.api_client import APIRequestError

    monkeypatch.setenv("OPENAI_API_KEY", "test")
    saved = tmp_path / "attempt-01.json"
    saved.write_text("original")
    model = ResponsesAdapter(model="gpt-5.6-luna", artifact_dir=tmp_path)
    with pytest.raises(APIRequestError, match="attempt_already_saved"):
        model.generate({"messages": [], "format": {}, "options": {"num_predict": 4096}})
    assert saved.read_text() == "original"


def test_transport_failure_is_saved_and_blocks_spend(monkeypatch, tmp_path):
    import pytest

    from causalbridge.llm.api_client import APIRequestError
    from causalbridge.llm.responses_adapter import BudgetExceeded

    monkeypatch.setenv("OPENAI_API_KEY", "test")

    def handler(request):
        raise httpx.ReadTimeout("uncertain server completion")

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        model = ResponsesAdapter(model="gpt-5.6-luna", client=client, artifact_dir=tmp_path)
        payload = {"messages": [], "format": {}, "options": {"num_predict": 4096}}
        with pytest.raises(APIRequestError, match="transport_error"):
            model.generate(payload)
        with pytest.raises(BudgetExceeded):
            model.generate(payload)
    assert json.loads((tmp_path / "attempt-01.json").read_text())["usage_unknown"] is True


def test_returned_model_mismatch_is_saved_and_charged(monkeypatch, tmp_path):
    import pytest

    from causalbridge.llm.api_client import APIRequestError

    monkeypatch.setenv("OPENAI_API_KEY", "test")

    def handler(request):
        return httpx.Response(
            200,
            json={
                "model": "different-model",
                "status": "completed",
                "usage": {"input_tokens": 100, "output_tokens": 20},
                "output": [],
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        model = ResponsesAdapter(model="gpt-5.6-luna", client=client, artifact_dir=tmp_path)
        with pytest.raises(APIRequestError, match="response_model_mismatch"):
            model.generate({"messages": [], "format": {}, "options": {"num_predict": 4096}})
    assert model.calls == 1 and model.spent_usd > 0
    assert (tmp_path / "attempt-01.json").exists()


def test_project_xai_key_overrides_shell_without_changing_openai(tmp_path, monkeypatch):
    import os

    from causalbridge.llm.responses_adapter import load_project_key

    monkeypatch.setenv("XAI_API_KEY", "inherited-xai-test")
    monkeypatch.setenv("OPENAI_API_KEY", "keep-openai-test")
    path = tmp_path / ".env"
    path.write_text('OPENAI_API_KEY=unused-test\nXAI_API_KEY="project-xai-test"\n')
    load_project_key(path, "XAI_API_KEY")
    assert os.environ["XAI_API_KEY"] == "project-xai-test"
    assert os.environ["OPENAI_API_KEY"] == "keep-openai-test"


def test_usage_cost_includes_cache_write_tiers_and_reasoning_once():
    from causalbridge.llm import responses_adapter as adapter

    assert hasattr(adapter, "responses_usage_cost")
    usage = dict(
        input_tokens=1000,
        output_tokens=200,
        input_tokens_details=dict(
            cached_tokens=100,
            cache_write_tokens=500,
            cache_write_tokens_details=dict(ttl_30m_tokens=300, ttl_12h_tokens=200),
        ),
        output_tokens_details=dict(reasoning_tokens=150),
    )
    # 400 regular + 100 cached + 300 short writes + 200 long writes, 200 output.
    assert adapter.responses_usage_cost(usage) == pytest.approx(0.000497)


def test_cache_write_cost_blocks_next_request_at_cumulative_cap(monkeypatch):
    from causalbridge.llm.responses_adapter import BudgetExceeded

    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    sent = []

    def handler(request):
        sent.append(request)
        return httpx.Response(
            200,
            json=dict(
                model="gpt-5.6-luna",
                status="completed",
                output_text="{}",
                usage=dict(
                    input_tokens=10000,
                    output_tokens=0,
                    input_tokens_details=dict(
                        cache_write_tokens=10000,
                        cache_write_tokens_details=dict(ttl_30m_tokens=0, ttl_12h_tokens=10000),
                    ),
                ),
            ),
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        adapter = ResponsesAdapter(model="gpt-5.6-luna", client=client, budget_usd=0.0051)
        frozen = dict(messages=[], format={}, options=dict(num_predict=1))
        adapter.generate(frozen)
        assert adapter.spent_usd == pytest.approx(0.005)
        with pytest.raises(BudgetExceeded):
            adapter.generate(frozen)
    assert len(sent) == 1


def test_reserve_uses_highest_cache_write_rate_before_sending(monkeypatch):
    from causalbridge.llm.responses_adapter import BudgetExceeded

    monkeypatch.setenv("OPENAI_API_KEY", "test-only")

    def forbidden(request):
        raise AssertionError("budget must block before sending")

    with httpx.Client(transport=httpx.MockTransport(forbidden)) as client:
        adapter = ResponsesAdapter(model="gpt-5.6-luna", client=client, budget_usd=0.0003)
        with pytest.raises(BudgetExceeded):
            adapter.generate(dict(messages=[], format={}, options=dict(num_predict=1)))


@pytest.mark.parametrize(
    "details",
    [
        dict(cached_tokens=1001),
        dict(
            cache_write_tokens=900,
            cache_write_tokens_details=dict(ttl_30m_tokens=500, ttl_12h_tokens=300),
        ),
        dict(cached_tokens=True),
    ],
)
def test_inconsistent_cache_usage_is_rejected(details):
    from causalbridge.llm import responses_adapter as adapter

    assert hasattr(adapter, "responses_usage_cost")
    with pytest.raises(ValueError):
        adapter.responses_usage_cost(
            dict(input_tokens=1000, output_tokens=2, input_tokens_details=details)
        )
