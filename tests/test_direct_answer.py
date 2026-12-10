import json
from pathlib import Path

import pytest
from test_pipeline import ScriptedModel

from causalbridge.pipeline import CausalBridge, RunTrace
from causalbridge.tools.reference import ReferenceBackend

LIVE = Path(__file__).parents[1] / "artifacts" / "final-delivery" / "track-a-live"


def direct(query, answer="positive", action="answer", working="0.7 - 0.3 = 0.4 > 0"):
    return json.dumps(
        {
            "working": working,
            "query": query.model_dump(mode="json"),
            "answer": answer,
            "response_action": action,
        }
    )


class Backend(ReferenceBackend):
    def execute(self, request, case):
        raise AssertionError("direct mode must not run a tool")


def test_direct_mode_makes_one_call_and_releases_unchecked(toy, query):
    model = ScriptedModel(direct(query))
    trace = CausalBridge(model, Backend(), answer_mode="direct").run(toy)
    assert [c.stage for c in trace.calls] == ["direct"]
    assert trace.verdict.status == "unchecked"
    assert trace.verdict.response_action == "answer"
    assert trace.verdict.answer == "positive"
    assert not trace.tool_executed and trace.tool_request is None
    assert trace.answer_mode == "direct" and trace.query_source == "llm_direct"
    assert trace.query == query and trace.direct_answer.working.startswith("0.7")
    assert trace.question_check is not None
    assert RunTrace.model_validate_json(trace.model_dump_json()) == trace


def test_direct_mode_releases_a_wrong_answer_unchanged(toy, query):
    # Nothing checks the answer: a wrong sign is released as given.
    model = ScriptedModel(direct(query, answer="negative"))
    trace = CausalBridge(model, Backend(), answer_mode="direct").run(toy)
    assert trace.verdict.response_action == "answer"
    assert trace.verdict.answer == "negative"


def test_direct_mode_abstention(toy, query):
    model = ScriptedModel(direct(query, answer=None, action="abstain"))
    trace = CausalBridge(model, Backend(), answer_mode="direct").run(toy)
    assert trace.verdict.status == "unsupported"
    assert trace.verdict.response_action == "abstain"
    assert trace.verdict.reason_code == "model_abstention"


def test_direct_mode_answer_without_value_is_a_format_error(toy, query):
    model = ScriptedModel(direct(query, answer=None))
    trace = CausalBridge(model, Backend(), answer_mode="direct").run(toy)
    assert trace.verdict.status == "execution_error"
    assert trace.verdict.reason_code == "structured_output_error"
    assert trace.failure_stage == "direct"


def test_direct_mode_bad_json_is_a_format_error(toy):
    trace = CausalBridge(ScriptedModel("not json"), Backend(), answer_mode="direct").run(toy)
    assert trace.verdict.status == "execution_error"
    assert trace.failure_stage == "direct"


def test_direct_prompt_shows_evidence_but_no_tool_table(toy, query):
    model = ScriptedModel(direct(query))
    CausalBridge(model, Backend(), answer_mode="direct").run(toy)
    system, user = (m["content"] for m in model.messages[0])
    assert "No tools" in system and "compute_effect" not in system
    payload = json.loads(user)["runtime_case"]
    assert payload["question"] == toy.question
    assert payload["visible_cpts"] and payload["assumptions"]


@pytest.mark.parametrize(
    "settings",
    [
        {"tool_selection": "canonical"},
        {"question_check": "enforce"},
        {"second_reading": "record"},
        {"answer_mode": "neither"},
    ],
)
def test_direct_mode_rejects_settings_it_cannot_honour(settings):
    with pytest.raises(ValueError):
        CausalBridge(ScriptedModel(), Backend(), **{"answer_mode": "direct", **settings})


def test_direct_mode_rejects_a_supplied_query(toy, query):
    bridge = CausalBridge(ScriptedModel(), Backend(), answer_mode="direct")
    with pytest.raises(ValueError):
        bridge.run(toy, query=query)


def test_tool_mode_is_the_default(toy, query):
    from test_second_reading import answered

    model = ScriptedModel(query.model_dump_json(), *answered(query))
    trace = CausalBridge(model, ReferenceBackend()).run(toy)
    assert trace.answer_mode == "tool" and trace.direct_answer is None
    assert [c.stage for c in trace.calls] == ["parse", "plan", "interpret"]


def test_archived_traces_still_load():
    import gzip

    path = LIVE / "traces.jsonl.gz"
    if not path.exists():
        pytest.skip("archived Track A traces not in this checkout")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        trace = RunTrace.model_validate_json(f.readline())
    assert trace.answer_mode == "tool" and trace.direct_answer is None
