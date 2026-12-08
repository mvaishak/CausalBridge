"""Checks for the Track A holdout (G011-G040).

Answers are recomputed exactly with fractions by truncated factorisation written
here, not with the reference adapter that built them.
"""

import inspect
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod

import networkx as nx
import pytest

from causalbridge.benchmark import holdout, pilot
from causalbridge.benchmark.holdout import WORDINGS, build_track_a_holdout, write_track_a_holdout
from causalbridge.llm import parser
from causalbridge.schemas import Query, RuntimeCase
from causalbridge.verifier import question_form


@pytest.fixture(scope="module")
def built():
    return build_track_a_holdout()


def exact_do(model: RuntimeCase, cause: str, outcome: str, value: int) -> Fraction:
    cpts = {c.node: c for c in model.visible_cpts}
    total = Fraction(0)
    for bits in product((0, 1), repeat=len(model.graph_nodes)):
        a = dict(zip(model.graph_nodes, bits, strict=True))
        if a[cause] != value or a[outcome] != 1:
            continue
        factors = []
        for node in model.graph_nodes:
            if node == cause:
                continue
            cpt = cpts[node]
            p = Fraction(str(cpt.p_one["".join(str(a[q]) for q in cpt.parents)]))
            factors.append(p if a[node] else 1 - p)
        total += prod(factors)
    return total


def exact_answer(model: RuntimeCase, query: Query) -> Fraction:
    if query.question_type == "intervention_probability":
        return exact_do(model, query.cause, query.outcome, query.intervention_value)
    return exact_do(model, query.cause, query.outcome, query.to_value) - exact_do(
        model, query.cause, query.outcome, query.from_value
    )


def test_same_build_every_time(built):
    again = build_track_a_holdout()
    assert [c.model_dump() for c in built[0]] == [c.model_dump() for c in again[0]]
    assert list(built[1]) == list(again[1])


def test_size_groups_and_mix(built):
    cases, oracle = built
    assert len(cases) == len(oracle) == 150
    groups = sorted({c.graph_group_id for c in cases})
    assert groups == [f"G{i:03d}" for i in range(11, 41)]
    assert len({c.case_id for c in cases}) == 150
    assert sum(r["answerable"] for r in oracle) == 90
    pilot_groups = {c.graph_group_id for c in pilot.build_track_a_pilot()[0]}
    assert not pilot_groups & set(groups)


def test_seeds_never_used_by_the_pilot(built):
    _, oracle = built
    pilot_seeds = {r.get("cpt_seed") for r in pilot.build_track_a_pilot()[1]}
    assert all(r["cpt_seed"] >= holdout.SEED_BASE for r in oracle)
    assert not pilot_seeds & {r["cpt_seed"] for r in oracle}


def test_runtime_cases_carry_no_oracle_fields(built):
    cases, oracle = built
    forbidden = {"answerable", "gold_answer", "target_value", "oracle_models", "query", "wording"}
    for case, row in zip(cases, oracle, strict=True):
        raw = json.loads(case.model_dump_json())
        assert not forbidden & raw.keys()
        assert raw["case_id"] == row["case_id"]
        assert "oracle" not in raw["case_id"]


def test_answerable_labels_match_exact_computation(built):
    cases, oracle = built
    for case, row in zip(cases, oracle, strict=True):
        if not row["answerable"] or row["question_kind"] in {"reachability", "reverse"}:
            continue
        model = RuntimeCase.model_validate(row["oracle_models"][0])
        query = Query.model_validate(row["query"])
        value = exact_answer(model, query)
        assert case.visible_cpts == model.visible_cpts  # complete CPTs are shown
        if query.question_type == "effect_direction":
            assert abs(value) >= Fraction(1, 20)
            assert row["gold_answer"] == ("positive" if value > 0 else "negative")
        else:
            assert abs(Fraction(row["gold_answer"]) - value) < Fraction(1, 10**9)


def test_unanswerable_labels_have_a_witness(built):
    cases, oracle = built
    for case, row in zip(cases, oracle, strict=True):
        if row["answerable"]:
            continue
        first, second = (RuntimeCase.model_validate(m) for m in row["oracle_models"])
        query = Query.model_validate(row["query"])
        assert set(first.graph_edges) == set(second.graph_edges) == set(case.graph_edges)
        shown = {c.node: c for c in case.visible_cpts}
        for model in (first, second):
            mine = {c.node: c for c in model.visible_cpts}
            assert all(mine[node] == cpt for node, cpt in shown.items())
        a, b = exact_answer(first, query), exact_answer(second, query)
        if query.question_type == "intervention_probability":
            assert abs(a - b) >= Fraction(1, 10)
        else:
            assert (a > 0 > b) or (b > 0 > a)


def test_structural_labels(built):
    cases, oracle = built
    for case, row in zip(cases, oracle, strict=True):
        graph = nx.DiGraph(list(case.graph_edges))
        graph.add_nodes_from(case.graph_nodes)
        query = Query.model_validate(row["query"])
        path = nx.has_path(graph, query.cause, query.outcome)
        if row["question_kind"] == "reachability":
            assert row["gold_answer"] is path
        if row["question_kind"] == "reverse":
            assert not path and row["gold_answer"] == "zero"


def test_every_kind_appears_in_every_wording(built):
    _, oracle = built
    seen = Counter((r["question_kind"], r["wording"]) for r in oracle)
    for kind in WORDINGS:
        for wording in ("template", "reworded_1", "reworded_2", "reworded_3"):
            assert seen[(kind, wording)] >= 3, (kind, wording)
    assert sum(r["wording"] != "template" for r in oracle) >= 100


def test_rewordings_are_not_in_the_prompt_or_the_question_check():
    sources = inspect.getsource(parser) + inspect.getsource(question_form)
    for kind, texts in WORDINGS.items():
        for text in texts[1:]:
            assert text.format(c="X", o="Y") not in sources, (kind, text)


def test_named_groups(built):
    cases, oracle = built
    named = {r["graph_group_id"] for r in oracle if r["named_variables"]}
    assert named == {f"G{i:03d}" for i in range(36, 41)}
    names = {n for c in cases if c.graph_group_id in named for n in c.graph_nodes}
    assert {"Smoking", "Tar", "Cancer", "Drug", "Recovery"} <= names


def test_first_twenty_groups_are_the_fallback(built):
    small = build_track_a_holdout(20)
    assert [c.case_id for c in small[0]] == [c.case_id for c in built[0][:100]]


def test_writer_keeps_oracle_separate(tmp_path):
    with pytest.raises(ValueError):
        write_track_a_holdout(tmp_path / "a.jsonl", tmp_path / "b.jsonl")
    write_track_a_holdout(tmp_path / "public" / "a.jsonl", tmp_path / "oracle" / "b.jsonl")
    public = (tmp_path / "public" / "a.jsonl").read_text()
    assert "gold_answer" not in public and "oracle_models" not in public
