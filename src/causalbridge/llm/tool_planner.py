"""Bind model-selected operations without silently repairing wrong selections.

canonical_proposal exists only for the O2 ablation, where it is labelled in the trace.
"""

from causalbridge.schemas import Proposal, Query, RuntimeCase, ToolRequest

CANONICAL_OPERATION = {
    "reachability": "has_directed_path",
    "effect_direction": "compute_effect",
    "effect_magnitude": "compute_effect",
    "intervention_probability": "compute_intervention",
    "adjustment_validity": "is_valid_adjustment_set",
}


def canonical_proposal(query: Query) -> Proposal:
    """Deterministic plan from the fixed table (ablation O2: code chooses the tool)."""
    operation = CANONICAL_OPERATION[query.question_type]
    return Proposal(query=query, requested_operation=operation, proposed_tool=operation)


def plan_request(query: Query, proposal: Proposal, case: RuntimeCase) -> ToolRequest:
    query.bind(case)
    if proposal.query != query:
        raise ValueError("Candidate query does not match parsed query")
    return ToolRequest(
        operation=proposal.proposed_tool, query=query, evidence_digest=case.evidence_digest()
    )
