import gzip
import json
from pathlib import Path

import pytest
from test_pipeline import ScriptedModel, candidate

from causalbridge.pipeline import CausalBridge, RunTrace
from causalbridge.schemas import Proposal, Query, RuntimeCase
from causalbridge.tools.reference import ReferenceBackend
from causalbridge.verifier.question_form import check_question, question_form

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "artifacts/final-delivery/track-a-live"


@pytest.mark.parametrize(
    ("question", "form"),
    [
        # The benchmark's own wordings.
        ("Does increasing X increase Y?", "direction"),
        ("Does increasing N1 affect N2?", "direction"),
        ("Does changing Y from 0 to 1 affect X?", "direction"),
        ("What is the effect of changing N0 from 0 to 1 on N2?", "magnitude"),
        ("Is there a directed path from X to Y?", "reachability"),
        # Reworded questions the rules were not written from.
        ("Does setting X to 1 increase Y?", "direction"),
        ("Does setting X to 1 increase the probability that Y = 1?", "direction"),
        ("Would forcing A to 1 lower B?", "direction"),
        ("By how much does Y change if we set X from 0 to 1?", "magnitude"),
        ("What is the probability that Y = 1 if we set X to 1?", "probability"),
        ("What is P(Y=1 | do(X=1))?", "probability"),
        ("Is {Z} a valid adjustment set for the effect of X on Y?", "adjustment"),
        ("Can Y be reached from X along directed edges?", "reachability"),
        ("Tell me about X and Y.", "unrecognized"),
    ],
)
def test_question_forms(question, form):
    assert question_form(question) == form


def case(question, nodes=("X", "Y")):
    return RuntimeCase(case_id="c", graph_nodes=nodes, graph_edges=(), question=question)


def test_the_x_to_y_example_is_flagged():
    # "Does setting X to 1 increase Y?" read as P(Y=1 | do(X=1)): one probability
    # instead of a comparison of do(X=1) and do(X=0).
    misread = Query(cause="X", outcome="Y", question_type="intervention_probability")
    check = check_question(case("Does setting X to 1 increase Y?"), misread)
    assert (check.status, check.reason_code) == ("mismatch", "question_quantity_mismatch")
    right = Query(cause="X", outcome="Y", question_type="effect_direction")
    assert check_question(case("Does setting X to 1 increase Y?"), right).status == "pass"


def test_direction_versus_size_is_a_separate_code():
    size = Query(cause="X", outcome="Y", question_type="effect_magnitude")
    check = check_question(case("Does increasing X increase Y?"), size)
    assert check.reason_code == "answer_form_mismatch"


@pytest.mark.parametrize(
    ("question", "cause", "outcome"),
    [
        ("Does changing Y from 0 to 1 affect X?", "Y", "X"),
        ("What is the probability that Y = 1 if we set X to 1?", "X", "Y"),
        ("What is P(Y=1 | do(X=1))?", "X", "Y"),
        ("Is there a directed path from Y to X?", "Y", "X"),
    ],
)
def test_swapped_roles_are_flagged(question, cause, outcome):
    form = question_form(question)
    qtype = {
        "direction": "effect_direction",
        "probability": "intervention_probability",
        "reachability": "reachability",
    }[form]
    swapped = Query(cause=outcome, outcome=cause, question_type=qtype)
    assert check_question(case(question), swapped).reason_code == "variable_role_mismatch"
    right = Query(cause=cause, outcome=outcome, question_type=qtype)
    assert check_question(case(question), right).status == "pass"


def test_unrecognized_wording_never_blocks():
    query = Query(cause="X", outcome="Y", question_type="intervention_probability")
    check = check_question(case("Tell me about X and Y."), query)
    assert check.status == "unrecognized"


def test_names_outside_the_graph_skip_the_role_check():
    query = Query(cause="X", outcome="Y", question_type="effect_direction")
    check = check_question(case("Does increasing smoking increase cancer?"), query)
    assert check.status == "pass" and check.cause is None


def test_correct_readings_of_all_50_benchmark_questions_pass():
    oracle = {}
    for line in (LIVE / "oracle.jsonl").read_text().splitlines():
        row = json.loads(line)
        oracle[row["case_id"]] = Query.model_validate(row["query"])
    with gzip.open(LIVE / "traces.jsonl.gz", "rt") as source:
        cases = [RuntimeCase.model_validate(json.loads(t)["runtime_case"]) for t in source]
    assert len(cases) == 50
    for item in cases:
        assert check_question(item, oracle[item.case_id]).status == "pass", item.case_id


def probability_case(toy):
    return toy.model_copy(update={"question": "Does setting X to 1 increase Y?"})


def misread_outputs():
    misread = Query(cause="X", outcome="Y", question_type="intervention_probability")
    plan = Proposal(
        query=misread,
        requested_operation="compute_intervention",
        proposed_tool="compute_intervention",
    ).model_dump_json()
    final = Proposal(
        query=misread,
        requested_operation="compute_intervention",
        proposed_tool="compute_intervention",
        proposed_answer=0.7,
    ).model_dump_json()
    return misread.model_dump_json(), plan, final


def test_record_mode_saves_the_finding_and_changes_nothing(toy):
    trace = CausalBridge(ScriptedModel(*misread_outputs()), ReferenceBackend()).run(
        probability_case(toy)
    )
    # The original pipeline releases the wrong quantity, exactly as in G006.
    assert trace.verdict.status == "verified"
    assert trace.question_check.reason_code == "question_quantity_mismatch"
    assert trace.question_check_mode == "record"


def test_enforce_mode_stops_before_planning(toy):
    model = ScriptedModel(*misread_outputs())
    trace = CausalBridge(model, ReferenceBackend(), question_check="enforce").run(
        probability_case(toy)
    )
    assert trace.verdict.response_action == "abstain"
    assert trace.verdict.reason_code == "question_quantity_mismatch"
    assert [c.stage for c in trace.calls] == ["parse"]
    assert RunTrace.model_validate_json(trace.model_dump_json()) == trace


def test_enforce_mode_still_answers_a_correct_reading(toy, query):
    model = ScriptedModel(
        query.model_dump_json(), candidate(query), candidate(query, proposed_answer="positive")
    )
    trace = CausalBridge(model, ReferenceBackend(), question_check="enforce").run(toy)
    assert trace.verdict.answer == "positive"
    assert trace.question_check.status == "pass"


def test_archived_traces_still_load():
    with gzip.open(LIVE / "traces.jsonl.gz", "rt") as source:
        first = RunTrace.model_validate_json(source.readline())
    assert first.question_check is None and first.question_check_mode == "record"


def test_bad_mode_is_rejected():
    with pytest.raises(ValueError):
        CausalBridge(ScriptedModel(), ReferenceBackend(), question_check="sometimes")


def test_replay_on_saved_run(tmp_path):
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "replay_question_check", ROOT / "scripts" / "replay_question_check.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    main = module.main

    out = tmp_path / "replay.json"
    assert main([str(LIVE / "traces.jsonl.gz"), str(LIVE / "oracle.jsonl"), str(out)]) == 0
    summary = json.loads(out.read_text())["summary"]
    assert summary["parse_flagged"] == summary["parse_wrong_by_oracle"] == 41
    assert summary["wrong_releases_stopped"] == ["G006_sign_complete"]
    assert summary["correct_releases_lost"] == []
