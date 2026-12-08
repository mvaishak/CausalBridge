"""Track A holdout: 30 new graph groups (G011-G040), ~150 questions, frozen before any run.

Same five-slot design as the ten-group pilot, so the two are comparable:

    slot 0  main question, graph only            -> unanswerable (opposite-effect witness)
    slot 1  main question, all CPTs except Y     -> unanswerable (same witness)
    slot 2  main question, complete CPTs         -> answerable
    slot 3  path question (X->Y, or Y->X = no)   -> answerable
    slot 4  reverse question ("does Y affect X") -> answerable, gold "zero"

What is new compared with the pilot:
- seeds never used by the pilot, and four graph shapes the pilot did not have;
- the main question type rotates over direction, size and single intervention
  probability (the pilot never asked for a single probability);
- every question type has its old template wording and three rewordings that were
  written for this file, not taken from prompt v2 or the question-check rules. About
  a quarter of the questions use the template and three quarters are reworded;
- the last five groups use real variable names (smoking, tar, cancer, ...).

The oracle rows record which wording each question uses, so results can be split
into template and reworded questions. Nothing from the oracle is copied into the
runtime cases.

    python -m causalbridge.benchmark.holdout
"""

import json
from pathlib import Path

import networkx as nx

from causalbridge.benchmark.generator import generate_cpts
from causalbridge.benchmark.pilot import _assumptions, _case, _oracle_row, _write_pilot
from causalbridge.benchmark.witness import validate_witness
from causalbridge.schemas import CPT, Query, RuntimeCase
from causalbridge.tools.graph import has_path
from causalbridge.tools.reference import intervention

FIRST_GROUP = 11
MIN_EFFECT = 0.05  # same floor the pilot used for sign cases
SEED_BASE = 5000  # pilot seeds were 38-100; nothing at or above 5000 has been used

# (family, nodes, edges); the cause is always X and the outcome always Y.
SHAPES = (
    ("confounded_direct", ("X", "Y", "Z"), (("Z", "X"), ("Z", "Y"), ("X", "Y"))),
    ("mediation", ("X", "M", "Y"), (("X", "M"), ("M", "Y"))),
    ("collider", ("X", "Y", "Z"), (("X", "Y"), ("Z", "Y"))),
    (
        "confounded_mediation",
        ("X", "Y", "Z", "M"),
        (("Z", "X"), ("Z", "Y"), ("X", "M"), ("M", "Y")),
    ),
    ("direct_with_isolate", ("X", "Y", "Z"), (("X", "Y"),)),
    (
        "parallel_mediators",
        ("X", "Y", "M", "N"),
        (("X", "M"), ("X", "N"), ("M", "Y"), ("N", "Y")),
    ),
    (
        "confounded_mediator",
        ("X", "Y", "Z", "M"),
        (("Z", "X"), ("Z", "M"), ("X", "M"), ("M", "Y")),
    ),
    (
        "collider_with_descendant",
        ("X", "Y", "Z", "W"),
        (("X", "Y"), ("Z", "Y"), ("Y", "W")),
    ),
    (
        "upstream_confounder",
        ("W", "Z", "X", "Y"),
        (("W", "Z"), ("Z", "X"), ("X", "Y"), ("W", "Y")),
    ),
    # Shapes the pilot did not have.
    ("long_chain", ("X", "A", "B", "Y"), (("X", "A"), ("A", "B"), ("B", "Y"))),
    ("mediator_plus_direct", ("X", "M", "Y"), (("X", "M"), ("M", "Y"), ("X", "Y"))),
    (
        "two_confounders",
        ("X", "Y", "Z", "W"),
        (("Z", "X"), ("Z", "Y"), ("W", "X"), ("W", "Y"), ("X", "Y")),
    ),
)

# Named groups: (family, {generic name: real name}, nodes, edges) for the report's examples.
NAMED = (
    ("mediation", {"X": "Smoking", "M": "Tar", "Y": "Cancer"}),
    ("confounded_direct", {"X": "Drug", "Y": "Recovery", "Z": "Severity"}),
    ("mediator_plus_direct", {"X": "Exercise", "M": "Weight", "Y": "BloodPressure"}),
    ("collider", {"X": "Sprinkler", "Y": "WetGrass", "Z": "Rain"}),
    ("confounded_mediation", {"X": "Advertising", "Y": "Sales", "Z": "Season", "M": "Visits"}),
)

MAIN_TYPES = (
    "effect_direction",
    "effect_magnitude",
    "effect_direction",
    "intervention_probability",
)

# Index 0 is the template wording the pilot used (or would use); 1-3 are new rewordings.
WORDINGS = {
    "effect_direction": (
        "Does changing {c} from 0 to 1 increase {o}?",
        "If we set {c} to 1 instead of 0, does {o} become more likely?",
        "Would forcing {c} on raise the chance of {o}?",
        "Does switching {c} from off to on make {o} = 1 more probable?",
    ),
    "effect_magnitude": (
        "What is the effect of changing {c} from 0 to 1 on {o}?",
        "By how much does {o} change if {c} goes from 0 to 1?",
        "How big is the causal effect of setting {c} to 1 rather than 0 on {o}?",
        "If we move {c} from 0 to 1, how much does the chance of {o} = 1 shift?",
    ),
    "intervention_probability": (
        "What is the probability that {o} = 1 if we set {c} to 1?",
        "If {c} is forced to 1, how likely is {o} to equal 1?",
        "Under the intervention do({c}=1), what is the chance that {o} is 1?",
        "Suppose we fix {c} at 1. What is P({o} = 1) then?",
    ),
    "reachability": (
        "Is there a directed path from {c} to {o}?",
        "Can {c} influence {o} through some chain of causes?",
        "Does any sequence of arrows lead from {c} to {o}?",
        "Is {o} downstream of {c} in this graph?",
    ),
    "reverse": (
        "Does changing {c} from 0 to 1 affect {o}?",
        "If we intervene on {c}, does {o} change?",
        "Would forcing {c} from 0 to 1 make any difference to {o}?",
        "Does setting {c} to 1 instead of 0 move {o} at all?",
    ),
}


def _wording(kind: str, index: int, cause: str, outcome: str) -> tuple[str, str]:
    text = WORDINGS[kind][index].format(c=cause, o=outcome)
    return text, "template" if index == 0 else f"reworded_{index}"


def _rename(nodes, edges, names):
    return (
        tuple(names.get(n, n) for n in nodes),
        tuple((names.get(a, a), names.get(b, b)) for a, b in edges),
    )


def _flip(model: RuntimeCase, outcome: str, case_id: str) -> RuntimeCase:
    """Same graph and every CPT except the outcome's, whose rows become 1 - p."""
    cpts = tuple(
        CPT(node=c.node, parents=c.parents, p_one={k: 1 - v for k, v in c.p_one.items()})
        if c.node == outcome
        else c
        for c in model.visible_cpts
    )
    return model.model_copy(update=dict(case_id=case_id, visible_cpts=cpts))


def _main_value(model: RuntimeCase, query: Query) -> float:
    if query.question_type == "intervention_probability":
        return intervention(model, query, query.intervention_value)
    return intervention(model, query, query.to_value) - intervention(model, query, query.from_value)


def _far_enough(query: Query, value: float) -> bool:
    if query.question_type == "intervention_probability":
        return abs(value - 0.5) >= MIN_EFFECT  # flipped model gives 1 - P
    return abs(value) >= MIN_EFFECT


def _group(index: int):
    """Return (group_id, family, nodes, edges, cause, outcome, named) for group `index`."""
    group_id = f"G{FIRST_GROUP + index:03d}"
    generic = 30 - len(NAMED)
    if index < generic:
        family, nodes, edges = SHAPES[index % len(SHAPES)]
        return group_id, family, nodes, edges, "X", "Y", False
    family, names = NAMED[index - generic]
    _, nodes, edges = next(s for s in SHAPES if s[0] == family)
    nodes, edges = _rename(nodes, edges, names)
    return group_id, family, nodes, edges, names["X"], names["Y"], True


def build_track_a_holdout(groups: int = 30) -> tuple[tuple[RuntimeCase, ...], tuple[dict, ...]]:
    visible, oracle = [], []
    for index in range(groups):
        group_id, family, nodes, edges, x, y, named = _group(index)
        graph = nx.DiGraph()
        graph.add_nodes_from(nodes)
        graph.add_edges_from(edges)
        main_type = MAIN_TYPES[index % len(MAIN_TYPES)]
        main_query = Query(cause=x, outcome=y, question_type=main_type)

        # First seed (from this group's own range) whose effect is clearly nonzero.
        for attempt in range(200):
            seed = SEED_BASE + 100 * index + attempt
            base = RuntimeCase(
                case_id=f"{group_id}_oracle_base",
                graph_group_id=group_id,
                graph_nodes=nodes,
                graph_edges=edges,
                question="(oracle model)",
                visible_cpts=generate_cpts(graph, seed=seed),
                assumptions=_assumptions(),
            )
            value = _main_value(base, main_query)
            if _far_enough(main_query, value):
                break
        else:
            raise RuntimeError(f"{group_id}: no seed gave a clear effect")
        flipped = _flip(base, y, f"{group_id}_oracle_flipped")
        shared = tuple(c for c in base.visible_cpts if c.node != y)

        # Check the witness: same visible evidence, different answers.
        if main_type == "intervention_probability":
            other = _main_value(flipped, main_query)
            if abs(value - other) < 2 * MIN_EFFECT:
                raise RuntimeError(f"{group_id}: probability witness too close")
        else:
            witness = validate_witness(base, flipped, None, main_query)
            validate_witness(base, flipped, None, main_query, visible_cpts=shared)
            value = witness.first_effect
        if main_type == "effect_direction":
            gold = "positive" if value > 0 else "negative"
        else:
            gold = value

        info = dict(base=base, group_id=group_id, family=family, seed=seed, named=named)

        def add(
            slot, kind, query, wording_index, evidence, answer, reason, models, info=info, **kw
        ):
            base, group_id = info["base"], info["group_id"]
            cause, outcome = (query.cause, query.outcome)
            question, wording = _wording(kind, wording_index, cause, outcome)
            case = _case(
                base, f"{group_id}_{slot}", question, evidence, visible_cpts=kw.get("cpts", ())
            )
            row = _oracle_row(
                case,
                query,
                answerable=answer is not None,
                gold_answer=answer,
                target_value=kw.get("target"),
                reason=reason,
                models=models,
                verification_status="structural_checked"
                if kw.get("structural")
                else "independently_checked",
            )
            row["verification_evidence"] = "tests/test_holdout.py"
            row.update(
                graph_family=info["family"],
                cpt_seed=info["seed"],
                wording=wording,
                question_kind=kind,
                named_variables=info["named"],
                split="holdout",
            )
            visible.append(case)
            oracle.append(row)

        # Wording rotates with the group and the slot, so each kind gets every wording.
        w = lambda slot, i=index: (i + i // 4 + slot) % 4  # noqa: E731
        add(
            "main_graph",
            main_type,
            main_query,
            w(0),
            "graph_only",
            None,
            "opposite_effect_witness_with_same_graph",
            (base, flipped),
        )
        add(
            "main_partial",
            main_type,
            main_query,
            w(1),
            "partial_cpts",
            None,
            "opposite_effect_witness_with_same_visible_cpts",
            (base, flipped),
            cpts=shared,
        )
        add(
            "main_complete",
            main_type,
            main_query,
            w(2),
            "complete_cpts",
            gold,
            "complete_cpts_identify_effect",
            (base,),
            cpts=base.visible_cpts,
            target=None if main_type == "effect_direction" else value,
        )

        forward = index % 2 == 0
        path_query = Query(
            cause=x if forward else y, outcome=y if forward else x, question_type="reachability"
        )
        reachable = has_path(base, path_query)
        if reachable != forward:
            raise RuntimeError(f"{group_id}: unexpected reachability")
        add(
            "path",
            "reachability",
            path_query,
            w(3),
            "graph_only",
            reachable,
            "directed_path_is_visible_in_graph" if reachable else "no_directed_path_in_graph",
            (base,),
            structural=True,
        )

        reverse_query = Query(cause=y, outcome=x, question_type="effect_direction")
        if has_path(base, reverse_query):
            raise RuntimeError(f"{group_id}: unexpected reverse path")
        add(
            "reverse_zero",
            "reverse",
            reverse_query,
            w(4),
            "graph_only",
            "zero",
            "no_directed_path_implies_zero_total_effect",
            (base,),
            target=0.0,
            structural=True,
        )
    return tuple(visible), tuple(oracle)


def write_track_a_holdout(runtime_path: Path, oracle_path: Path, groups: int = 30) -> None:
    _write_pilot(runtime_path, oracle_path, *build_track_a_holdout(groups))


if __name__ == "__main__":
    write_track_a_holdout(
        Path("data/holdout/track_a_holdout.jsonl"),
        Path("data/oracle/track_a_holdout_oracle.jsonl"),
    )
    print(json.dumps({"written": "data/holdout/track_a_holdout.jsonl"}))
