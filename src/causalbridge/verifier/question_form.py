"""Check the LLM's reading of a question against the question's own words (Fix 3).

Every later stage (planner, tool, verifier) works from the LLM's parsed ``Query``. If
the LLM misreads the question, the tool computes the wrong quantity correctly and the
operation check passes, because it compares against that same parse. This module is
the one place that goes back to the original wording.

It reads only the question text and the graph's node names; it never sees benchmark
labels. It is deliberately conservative: when the wording is not recognised it reports
``unrecognized`` and blocks nothing, so it cannot turn a question it cannot read into
a refusal. It does not answer the question or repair the parse; the LLM's reading is
either confirmed or flagged.

Known limit: the rules were written against templated benchmark questions. Reworded
questions must be tested before claiming they generalise.
"""

import re
from typing import Literal

from causalbridge.schemas import Query, Record, RuntimeCase

QuestionForm = Literal[
    "direction", "magnitude", "probability", "reachability", "adjustment", "unrecognized"
]

# What the question asks for -> the parsed question_type that answers it.
REQUIRED_TYPE = {
    "direction": "effect_direction",
    "magnitude": "effect_magnitude",
    "probability": "intervention_probability",
    "reachability": "reachability",
    "adjustment": "adjustment_validity",
}
# Comparisons of two interventions (do(X=1) vs do(X=0)); the rest are single quantities.
COMPARISON = {"effect_direction", "effect_magnitude"}

_YES_NO = r"^\s*(does|do|did|would|will|can|could|is|are|might)\b"
_EFFECT_VERB = (
    r"\b(increase|increases|decrease|decreases|raise|raises|lower|lowers|reduce|reduces|"
    r"affect|affects|change|changes|influence|influences)\b"
)
_ACTION = r"(?:increasing|decreasing|raising|lowering|changing|setting|intervening on|forcing)"
_NAME = r"([A-Za-z_][A-Za-z0-9_]*)"


class QuestionCheck(Record):
    form: QuestionForm
    status: Literal["pass", "mismatch", "unrecognized"]
    reason_code: str
    required_type: str | None = None
    cause: str | None = None
    outcome: str | None = None


def question_form(question: str) -> QuestionForm:
    text = question.strip().lower()
    if re.search(r"\bdirected path\b|\bpath from\b|\breachable\b|\breach(es|ed)?\b", text):
        return "reachability"
    if re.search(r"\badjust|\bback-?door\b|\bcontrol(ling)? for\b", text):
        return "adjustment"
    # Yes/no question about an effect. Checked before "probability" so that
    # "Does setting X to 1 increase the probability that Y = 1?" is a comparison.
    if re.search(_YES_NO, text) and re.search(_EFFECT_VERB, text):
        return "direction"
    if re.search(
        r"\bhow much\b|\bby how much\b|\bwhat is the (average |causal |total )?effect\b"
        r"|\bsize of the effect\b|\bhow (large|big|strong)\b",
        text,
    ):
        return "magnitude"
    if re.search(r"\bprobability\b|\bchance\b|\blikel(y|ihood)\b|\bp\s*\(", text):
        return "probability"
    return "unrecognized"


def _roles(question: str, nodes: set[str]) -> tuple[str | None, str | None]:
    """Cause and outcome named in the question, if they are graph variables."""
    patterns = (
        rf"\bpath from {_NAME} to {_NAME}",
        rf"\beffect of (?:{_ACTION} )?{_NAME}\b.*?\bon {_NAME}",
        rf"\b{_ACTION} {_NAME}\b.*?{_EFFECT_VERB}(?: the probability (?:that|of) )?\s*{_NAME}",
        rf"\bprobability (?:that|of) {_NAME}\b.*?\b(?:set|force|setting|forcing) {_NAME}",
        rf"\bp\s*\(\s*{_NAME}\s*=\s*[01]\s*\|\s*do\s*\(\s*{_NAME}",
    )
    for index, pattern in enumerate(patterns):
        match = re.search(pattern, question, flags=re.IGNORECASE)
        if not match:
            continue
        names = [g for g in match.groups() if g is not None]
        names = [g for g in names if g.lower() not in _VERB_WORDS]
        if len(names) < 2:
            continue
        first, second = names[0], names[-1]
        # Probability phrasings name the outcome first.
        cause, outcome = (second, first) if index >= 3 else (first, second)
        lookup = {n.lower(): n for n in nodes}
        cause, outcome = lookup.get(cause.lower()), lookup.get(outcome.lower())
        if cause and outcome and cause != outcome:
            return cause, outcome
    return None, None


_VERB_WORDS = {
    "increase", "increases", "decrease", "decreases", "raise", "raises", "lower", "lowers",
    "reduce", "reduces", "affect", "affects", "change", "changes", "influence", "influences",
}  # fmt: skip


def check_question(case: RuntimeCase, query: Query) -> QuestionCheck:
    """Compare the parsed query with what the original question asks for."""
    form = question_form(case.question)
    if form == "unrecognized":
        return QuestionCheck(form=form, status="unrecognized", reason_code="form_unrecognized")
    required = REQUIRED_TYPE[form]
    cause, outcome = _roles(case.question, set(case.graph_nodes))
    found = dict(form=form, required_type=required, cause=cause, outcome=outcome)
    if query.question_type != required:
        both_comparisons = query.question_type in COMPARISON and required in COMPARISON
        code = "answer_form_mismatch" if both_comparisons else "question_quantity_mismatch"
        return QuestionCheck(status="mismatch", reason_code=code, **found)
    if cause and outcome and (query.cause, query.outcome) != (cause, outcome):
        return QuestionCheck(status="mismatch", reason_code="variable_role_mismatch", **found)
    return QuestionCheck(status="pass", reason_code="question_consistent", **found)


EXPLANATION = {
    "question_quantity_mismatch": (
        "The parsed question asks for a different quantity than the original wording "
        "(for example one intervention's probability instead of a comparison of two)."
    ),
    "answer_form_mismatch": (
        "The parsed question would answer in a different form than the original asks "
        "for (a direction instead of a size, or the reverse)."
    ),
    "variable_role_mismatch": (
        "The parsed cause and outcome differ from the variables the question names."
    ),
}
