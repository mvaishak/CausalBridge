import gzip
from pathlib import Path

import pytest
from test_pipeline import ScriptedModel, candidate

from causalbridge.pipeline import CausalBridge, RunTrace
from causalbridge.schemas import Query
from causalbridge.tools.reference import ReferenceBackend

LIVE = Path(__file__).parents[1] / "artifacts" / "final-delivery" / "track-a-live"


def answered(query):
    return candidate(query), candidate(query, proposed_answer="positive")


def test_off_by_default_makes_no_extra_call(toy, query):
    model = ScriptedModel(query.model_dump_json(), *answered(query))
    trace = CausalBridge(model, ReferenceBackend()).run(toy)
    assert trace.second_reading_mode == "off" and trace.second_reading is None
    assert [c.stage for c in trace.calls] == ["parse", "plan", "interpret"]


def test_record_mode_saves_agreement_and_still_answers(toy, query):
    model = ScriptedModel(query.model_dump_json(), query.model_dump_json(), *answered(query))
    trace = CausalBridge(model, ReferenceBackend(), second_reading="record").run(toy)
    assert trace.second_reading.status == "agree"
    assert trace.verdict.answer == "positive"
    assert [c.stage for c in trace.calls] == ["parse", "second_reading", "plan", "interpret"]
    assert RunTrace.model_validate_json(trace.model_dump_json()) == trace


def flipped(query):
    return query.model_copy(update={"cause": "Y", "outcome": "X"})


def test_record_mode_saves_disagreement_and_changes_nothing(toy, query):
    model = ScriptedModel(
        query.model_dump_json(), flipped(query).model_dump_json(), *answered(query)
    )
    trace = CausalBridge(model, ReferenceBackend(), second_reading="record").run(toy)
    assert trace.second_reading.status == "disagree"
    assert trace.second_reading.differences == ("cause", "outcome")
    assert trace.verdict.answer == "positive"


def test_enforce_mode_abstains_when_readings_disagree(toy, query):
    other = Query(cause="X", outcome="Y", question_type="intervention_probability")
    model = ScriptedModel(query.model_dump_json(), other.model_dump_json())
    trace = CausalBridge(model, ReferenceBackend(), second_reading="enforce").run(toy)
    assert trace.verdict.response_action == "abstain"
    assert trace.verdict.status == "wrong_operation"
    assert trace.verdict.reason_code == "second_reading_disagrees"
    assert not trace.tool_executed


def test_a_failed_second_reading_never_blocks(toy, query):
    model = ScriptedModel(query.model_dump_json(), RuntimeError("timeout"), *answered(query))
    trace = CausalBridge(model, ReferenceBackend(), second_reading="enforce").run(toy)
    assert trace.second_reading.status == "failed"
    assert trace.verdict.answer == "positive"


def test_second_reader_can_be_another_model_with_the_fixed_prompt(toy, query):
    main = ScriptedModel(query.model_dump_json(), *answered(query))
    reader = ScriptedModel(query.model_dump_json())
    trace = CausalBridge(
        main,
        ReferenceBackend(),
        prompt_version="1.0",
        second_reading="record",
        second_reader=reader,
    ).run(toy)
    assert trace.second_reading.status == "agree"
    assert len(reader.messages) == 1 and len(main.messages) == 3
    # The second reading uses the v2 question prompt even when the main prompt is 1.0.
    assert reader.messages[0][0]["content"] != main.messages[0][0]["content"]


def test_skipped_when_the_query_is_supplied(toy, query):
    model = ScriptedModel(*answered(query))
    trace = CausalBridge(model, ReferenceBackend(), second_reading="enforce").run(toy, query=query)
    assert trace.second_reading is None and trace.verdict.answer == "positive"


def test_bad_mode_is_rejected():
    with pytest.raises(ValueError):
        CausalBridge(ScriptedModel(), ReferenceBackend(), second_reading="sometimes")


def test_archived_traces_still_load():
    with gzip.open(LIVE / "traces.jsonl.gz", "rt") as source:
        first = RunTrace.model_validate_json(source.readline())
    assert first.second_reading is None and first.second_reading_mode == "off"
