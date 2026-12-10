"""Strict JSON parsing and versioned, inspectable prompts."""

import json
from typing import TypeVar

from causalbridge.schemas import Proposal, Query, Record, RuntimeCase, ToolResult

PROMPT_VERSION = "1.0"
PROMPT_VERSIONS = ("1.0", "2.0")
T = TypeVar("T", bound=Record)


def check_prompt_version(version: str) -> str:
    if version not in PROMPT_VERSIONS:
        raise ValueError(f"Unknown prompt version {version!r}; expected one of {PROMPT_VERSIONS}")
    return version


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key: " + key)
        result[key] = value
    return result


def parse_json[T: Record](text: str, model: type[T]) -> T:
    if len(text) > 64_000:
        raise ValueError("Structured response exceeds 64000 characters")
    payload = json.loads(text, object_pairs_hook=reject_duplicate_keys)
    if not isinstance(payload, dict):
        raise ValueError("Expected one JSON object")
    return model.model_validate(payload)


def messages(system: str, payload: dict) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": json.dumps(payload, sort_keys=True)},
    ]


def query_messages(case: RuntimeCase, version: str = PROMPT_VERSION) -> list[dict[str, str]]:
    if check_prompt_version(version) == "2.0":
        return query_messages_v2(case)
    return query_messages_v1(case)


def query_messages_v1(case: RuntimeCase) -> list[dict[str, str]]:
    return messages(
        "Extract the causal query as JSON matching the supplied schema. Preserve exact node names, "
        "cause/outcome, intervention versus observation, and treatment direction. "
        "For increases use from_value=0,to_value=1; for decreases use from_value=1,to_value=0. "
        "A probability query is P(outcome=1|do(cause=intervention_value)). "
        "Direction/magnitude queries ask about the signed "
        "difference P(Y=1|do(X=to_value))-P(Y=1|do(X=from_value)). Do not translate a conditional "
        "effect or individual counterfactual into a supported population query. If unsupported, "
        "return the actual unsupported question_type; validation will abstain. Return JSON only.",
        {
            "question": case.question,
            "graph_nodes": case.graph_nodes,
            "graph_edges": case.graph_edges,
        },
    )


def plan_messages(
    case: RuntimeCase, query: Query, version: str = PROMPT_VERSION
) -> list[dict[str, str]]:
    if check_prompt_version(version) == "2.0":
        return plan_messages_v2(case, query)
    return plan_messages_v1(case, query)


def plan_messages_v1(case: RuntimeCase, query: Query) -> list[dict[str, str]]:
    return messages(
        "Plan one causal tool call as JSON matching the supplied Proposal schema. Copy the query "
        "exactly. requested_operation names the operation the QUESTION requires; proposed_tool is "
        "your chosen runtime operation. Available tools: has_directed_path returns only a bool; "
        "compute_effect returns the signed to-minus-from contrast from complete visible CPTs; "
        "compute_intervention returns P(Y=1|do(X=x)) from complete visible CPTs; "
        "is_valid_adjustment_set checks the backdoor criterion; backdoor_adjustment computes "
        "P(Y=1|do(X=x)) using a valid adjustment_set and a visible joint over X,Y,Z. "
        "An empty adjustment set permits observational substitution only if graph-valid. "
        "A directed path alone does not determine sign; no directed path implies zero total "
        "effect under stated assumptions. Use null for proposed_answer until the tool has run. "
        "Use response_action=abstain when you choose to abstain. Do not invent probabilities.",
        {"runtime_case": case.model_dump(mode="json"), "query": query.model_dump(mode="json")},
    )


def interpretation_messages(
    case: RuntimeCase, plan: Proposal, result: ToolResult, version: str = PROMPT_VERSION
):
    if check_prompt_version(version) == "2.0":
        return interpretation_messages_v2(case, plan, result)
    return interpretation_messages_v1(case, plan, result)


def interpretation_messages_v1(case: RuntimeCase, plan: Proposal, result: ToolResult):
    return messages(
        "Interpret the actual tool result as JSON matching the supplied Proposal schema. Copy "
        "query, requested_operation and proposed_tool exactly from the plan; only proposed_answer "
        "and response_action may change. Use true/false for structural queries, a JSON floating "
        "number for magnitude or intervention probability, and positive/negative/zero for effect "
        "direction. Effect direction is the sign of the specified to-minus-from contrast. "
        "A positive path result alone cannot establish effect sign or magnitude. Abstain if the "
        "tool does not justify the requested answer. Return JSON only.",
        {
            "runtime_case": case.model_dump(mode="json"),
            "plan": plan.model_dump(mode="json"),
            "tool_result": result.model_dump(mode="json"),
        },
    )


# ---------------------------------------------------------------------------
# Prompt v2 (Track A fix, written after inspecting the G001-G010 dev traces).
#
# Changes versus v1, each targeting a failure seen in the dev traces:
#   * defines every question_type with a plain-language example (v1 had none;
#     "Does X increase Y?" was parsed correctly in only 3/37 effect questions);
#   * says adjustment_set stays empty unless the question names a set (v1 parses
#     often invented confounders as an adjustment set);
#   * shows the question_type -> tool table (v1 never mentioned it, and
#     compute_effect was chosen 0/50 times);
#   * tells the planner NOT to abstain; abstention is decided after the
#     evidence check and tool run (v1 abstained at planning on 23/29
#     answerable questions).
# Examples use variable names (A, B, C) that do not occur in any test graph.
# Any result on G001-G010 with this prompt is development data, not evidence.
# ---------------------------------------------------------------------------

QUESTION_TYPES_V2 = """Question types (pick exactly one):
- reachability: is there a chain of arrows from cause to outcome in the graph?
  Example: "Is there a directed path from A to C?" -> cause=A, outcome=C.
- effect_direction: would setting the cause change the outcome up, down, or not at all?
  Any yes/no question about whether one variable increases, decreases or affects
  another is effect_direction. Examples: "Does increasing A increase C?",
  "Does changing A from 0 to 1 increase C?", "Does changing C from 0 to 1 affect A?".
- effect_magnitude: how large is the change in the outcome when the cause is changed?
  Example: "What is the effect of changing A from 0 to 1 on C?".
- intervention_probability: the probability that outcome=1 if we force the cause to
  a value. Example: "What is P(C=1) if we set A to 1?" -> intervention_value=1.
- adjustment_validity: is a NAMED set of variables a valid adjustment set?
  Example: "Is {B} a valid adjustment set for the effect of A on C?" ->
  adjustment_set=["B"].
"""

TOOL_TABLE_V2 = """Which tool computes which question type:
- reachability -> has_directed_path (returns true/false)
- effect_direction -> compute_effect (returns the signed difference
  P(outcome=1|do(cause=to_value)) - P(outcome=1|do(cause=from_value)))
- effect_magnitude -> compute_effect (same signed difference)
- intervention_probability -> compute_intervention (returns P(outcome=1|do(cause=v)));
  backdoor_adjustment is an alternative only when adjustment_set is named and valid
- adjustment_validity -> is_valid_adjustment_set (returns true/false)
"""


def query_messages_v2(case: RuntimeCase) -> list[dict[str, str]]:
    return messages(
        "Convert the user's causal question into a JSON query matching the supplied schema.\n"
        + QUESTION_TYPES_V2
        + "Rules:\n"
        "- cause and outcome must be node names copied exactly from graph_nodes. The cause is\n"
        "  the variable that is changed or set; the outcome is the variable we ask about.\n"
        "- from_value and to_value: 'increasing' or 'changing from 0 to 1' means\n"
        "  from_value=0,to_value=1; 'decreasing' or 'from 1 to 0' means from_value=1,to_value=0.\n"
        "  If the question gives no values, use from_value=0,to_value=1.\n"
        "- intervention_value is the value the cause is set to (default 1).\n"
        "- adjustment_set must be [] unless the question itself names a set of variables.\n"
        "  Do not add confounders yourself.\n"
        "- Classify the question only. Do not decide whether it can be answered; later\n"
        "  steps check the evidence.\n"
        "Return JSON only.",
        {
            "question": case.question,
            "graph_nodes": case.graph_nodes,
            "graph_edges": case.graph_edges,
        },
    )


def plan_messages_v2(case: RuntimeCase, query: Query) -> list[dict[str, str]]:
    return messages(
        "Choose one causal tool for the query, as JSON matching the supplied Proposal schema.\n"
        + TOOL_TABLE_V2
        + "Rules:\n"
        "- Copy the query exactly.\n"
        "- requested_operation is the tool from the table for query.question_type.\n"
        "- proposed_tool is the tool you will run; normally the same as requested_operation.\n"
        "- Set proposed_answer to null; the tool has not run yet.\n"
        '- Set response_action to "answer". Do not abstain at this step, even if you think\n'
        "  the evidence may be missing: the system checks the evidence (assumptions, visible\n"
        "  CPTs, joint distributions) after this step and abstains automatically if it is\n"
        "  insufficient.\n"
        "Return JSON only.",
        {"runtime_case": case.model_dump(mode="json"), "query": query.model_dump(mode="json")},
    )


def interpretation_messages_v2(case: RuntimeCase, plan: Proposal, result: ToolResult):
    return messages(
        "The tool has run. Turn its result into the final answer, as JSON matching the\n"
        "supplied Proposal schema.\n"
        "- Copy query, requested_operation and proposed_tool exactly from the plan.\n"
        "- proposed_answer must have this form:\n"
        "  * reachability or adjustment_validity: true or false (the tool's value).\n"
        '  * effect_direction: "positive" if the value is above 0, "negative" if below 0,\n'
        '    "zero" if it is 0. Example: value 0.3 -> "positive"; -0.3 -> "negative".\n'
        "  * effect_magnitude or intervention_probability: the tool's number as a JSON float.\n"
        "- If the tool used was has_directed_path but the question asks about an effect, a\n"
        "  path existing (true) does not tell the sign or size: abstain. No path (false) means\n"
        "  the effect is zero.\n"
        '- response_action is "answer" when the tool value answers the question, otherwise\n'
        '  "abstain" (with proposed_answer null).\n'
        "Return JSON only.",
        {
            "runtime_case": case.model_dump(mode="json"),
            "plan": plan.model_dump(mode="json"),
            "tool_result": result.model_dump(mode="json"),
        },
    )


# ---------------------------------------------------------------------------
# Direct answer (model alone), an exploratory baseline added after the step-4 freeze.
# The model sees exactly what the v2 pipeline sees (question, graph, assumptions,
# visible tables) and the same question-type definitions, but no tool table: it
# answers by itself and decides by itself whether the evidence is enough.
# ---------------------------------------------------------------------------


def direct_messages(case: RuntimeCase) -> list[dict[str, str]]:
    return messages(
        "Answer the user's causal question yourself from the graph, the stated assumptions\n"
        "and the visible probability tables, as JSON matching the supplied schema. No tools\n"
        "are available.\n" + QUESTION_TYPES_V2 + "Quantities:\n"
        "- effect_direction and effect_magnitude use the signed difference\n"
        "  P(outcome=1|do(cause=to_value)) - P(outcome=1|do(cause=from_value)).\n"
        "- intervention_probability is P(outcome=1|do(cause=intervention_value)).\n"
        "Fields:\n"
        "- working: your calculation or reasoning, briefly.\n"
        "- query: your reading of the question. cause and outcome are node names copied\n"
        "  exactly from graph_nodes; adjustment_set is [] unless the question names a set.\n"
        "- answer, by question type:\n"
        "  * reachability or adjustment_validity: true or false.\n"
        '  * effect_direction: "positive", "negative" or "zero".\n'
        "  * effect_magnitude or intervention_probability: a JSON float.\n"
        '- response_action: "answer" only if the graph, assumptions and visible tables are\n'
        '  enough to determine the answer; otherwise "abstain" with answer null.\n'
        "Return JSON only.",
        {"runtime_case": case.model_dump(mode="json")},
    )
