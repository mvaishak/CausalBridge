import gzip
import json
from pathlib import Path

import pytest

from causalbridge.cli import parser as cli_parser
from causalbridge.cli import read_gold_queries
from causalbridge.llm.parser import (
    interpretation_messages,
    plan_messages,
    query_messages,
)
from causalbridge.pipeline import CausalBridge, RunTrace
from causalbridge.schemas import Proposal, Query, RuntimeCase, ToolRequest, ToolResult
from causalbridge.tools.reference import ReferenceBackend
from tests.test_pipeline import ScriptedModel, candidate

ARCHIVE = Path(__file__).parents[1] / "artifacts/final-delivery/track-a-live/traces.jsonl.gz"


def test_v1_prompts_match_archived_live_run_exactly():
    with gzip.open(ARCHIVE, "rt", encoding="utf-8") as source:
        traces = [json.loads(line) for line in source]
    checked = 0
    for raw in traces:
        case = RuntimeCase.model_validate(raw["runtime_case"])
        calls = {c["stage"]: c["messages"] for c in raw["calls"]}
        assert calls["parse"] == query_messages(case)
        if "plan" in calls:
            assert calls["plan"] == plan_messages(case, Query.model_validate(raw["query"]))
            checked += 1
    assert checked > 40
    # Archived traces have no new fields and must still load with v1 defaults.
    trace = RunTrace.model_validate(traces[0])
    assert (trace.prompt_version, trace.abstain_stage, trace.tool_selection) == (
        "1.0",
        "plan",
        "model",
    )


def test_v2_prompts_define_types_tools_and_do_not_invite_plan_abstention(toy, query):
    parse = query_messages(toy, "2.0")[0]["content"]
    plan = plan_messages(toy, query, "2.0")[0]["content"]
    assert all(t in parse for t in Query.model_fields["question_type"].annotation.__args__)
    assert "Do not add confounders" in parse
    assert "effect_direction -> compute_effect" in plan
    assert "Do not abstain at this step" in plan
    assert query_messages(toy, "2.0")[1] == query_messages(toy)[1]  # same user payload


def test_unknown_prompt_version_is_rejected(toy):
    with pytest.raises(ValueError):
        query_messages(toy, "3.0")
    with pytest.raises(ValueError):
        CausalBridge(ScriptedModel(), ReferenceBackend(), prompt_version="3.0")
    with pytest.raises(ValueError):
        CausalBridge(ScriptedModel(), ReferenceBackend(), abstain_stage="never")


def test_plan_abstention_stops_run_under_original_protocol(toy, query):
    model = ScriptedModel(query.model_dump_json(), candidate(query, response_action="abstain"))
    trace = CausalBridge(model, ReferenceBackend()).run(toy)
    assert trace.verdict.reason_code == "model_abstention"
    assert not trace.tool_executed
    assert trace.plan_abstained is True


def test_after_check_runs_tool_despite_plan_abstention(toy, query):
    model = ScriptedModel(
        query.model_dump_json(),
        candidate(query, response_action="abstain"),
        candidate(query, proposed_answer="positive"),
    )
    trace = CausalBridge(
        model, ReferenceBackend(), prompt_version="2.0", abstain_stage="after_check"
    ).run(toy)
    assert trace.tool_executed
    assert trace.plan_abstained is True
    assert trace.verdict.status == "verified"
    assert trace.verdict.answer == "positive"
    assert (trace.prompt_version, trace.abstain_stage) == ("2.0", "after_check")
    shown = json.loads(model.messages[-1][1]["content"])["plan"]
    assert shown["response_action"] == "answer"
    assert shown["proposed_answer"] is None
    assert trace.plan.response_action == "abstain"  # the real plan is kept in the trace


def test_after_check_still_abstains_when_evidence_is_missing(toy, query):
    graph_only = toy.model_copy(update={"visible_cpts": ()})
    model = ScriptedModel(query.model_dump_json(), candidate(query, response_action="abstain"))
    trace = CausalBridge(model, ReferenceBackend(), abstain_stage="after_check").run(graph_only)
    assert trace.verdict.reason_code == "missing_evidence"
    assert "complete_visible_cpts" in trace.verdict.missing_evidence
    assert not trace.tool_executed
    assert [c.stage for c in trace.calls] == ["parse", "plan"]


def test_canonical_tool_selection_skips_plan_call(toy):
    wrong = Query(cause="X", outcome="Y", question_type="effect_direction")
    model = ScriptedModel(wrong.model_dump_json(), candidate(wrong, proposed_answer="positive"))
    trace = CausalBridge(
        model, ReferenceBackend(), prompt_version="2.0", tool_selection="canonical"
    ).run(toy)
    assert [c.stage for c in trace.calls] == ["parse", "interpret"]
    assert trace.plan.proposed_tool == "compute_effect"
    assert trace.tool_selection == "canonical"
    assert trace.verdict.status == "verified"


@pytest.mark.parametrize(
    ("question_type", "operation"),
    [
        ("reachability", "has_directed_path"),
        ("effect_magnitude", "compute_effect"),
        ("intervention_probability", "compute_intervention"),
        ("adjustment_validity", "is_valid_adjustment_set"),
    ],
)
def test_canonical_plan_uses_fixed_table(toy, question_type, operation):
    q = Query(cause="X", outcome="Y", question_type=question_type)
    model = ScriptedModel(q.model_dump_json(), "{}")
    trace = CausalBridge(model, ReferenceBackend(), tool_selection="canonical").run(toy)
    assert trace.plan == Proposal(query=q, requested_operation=operation, proposed_tool=operation)


def test_v2_interpretation_explains_answer_forms(toy, query):
    plan = Proposal(
        query=query, requested_operation="compute_effect", proposed_tool="compute_effect"
    )
    request = ToolRequest(operation="compute_effect", query=query, evidence_digest="d")
    text = interpretation_messages(toy, plan, ToolResult(request=request, value=0.4), "2.0")
    assert 'value 0.3 -> "positive"' in text[0]["content"]
    assert "tool_result" in text[1]["content"]


def test_gold_queries_read_only_query_field(tmp_path, query):
    path = tmp_path / "gold.jsonl"
    path.write_text(
        json.dumps({"case_id": "toy", "query": query.model_dump(), "gold_answer": "positive"})
        + "\n"
    )
    assert read_gold_queries(path) == {"toy": query}
    path.write_text(path.read_text() * 2)
    with pytest.raises(ValueError):
        read_gold_queries(path)


def test_cli_defaults_reproduce_original_protocol():
    args = cli_parser().parse_args(["run", "--input", "a", "--output", "b"])
    assert (args.prompt_version, args.abstain_stage, args.tool_selection, args.gold_queries) == (
        "1.0",
        "plan",
        "model",
        None,
    )
