"""Vaishak's public orchestration entry point and evaluation trace."""

from time import perf_counter
from typing import Literal
from uuid import uuid4

from pydantic import Field, ValidationError

from causalbridge.llm.api_client import GenerationConfig
from causalbridge.llm.client import Generation, GenerationFailure, JSONModel
from causalbridge.llm.parser import (
    PROMPT_VERSION,
    check_prompt_version,
    direct_messages,
    interpretation_messages,
    parse_json,
    plan_messages,
    query_messages,
    query_messages_v2,
)
from causalbridge.llm.tool_planner import canonical_proposal, plan_request
from causalbridge.schemas import (
    DirectAnswer,
    Proposal,
    Query,
    Record,
    RuntimeCase,
    ToolRequest,
    ToolResult,
    Verdict,
)
from causalbridge.tools.protocol import ToolBackend
from causalbridge.verifier.contracts import abstention, check_operation, check_preconditions, verify
from causalbridge.verifier.question_form import EXPLANATION, QuestionCheck, check_question


class LLMCall(Record):
    stage: str
    messages: tuple[dict[str, str], ...]
    output_schema: dict
    generation: Generation | None = None
    error: str | None = None


AbstainStage = Literal["plan", "after_check"]
ToolSelection = Literal["model", "canonical"]
QuestionCheckMode = Literal["record", "enforce"]
SecondReadingMode = Literal["off", "record", "enforce"]
AnswerMode = Literal["tool", "direct"]
# Fields compared between the two readings of the question.
READING_FIELDS = (
    "question_type",
    "cause",
    "outcome",
    "from_value",
    "to_value",
    "intervention_value",
    "adjustment_set",
)


class SecondReading(Record):
    """An independent second reading of the question, compared with the first."""

    status: Literal["agree", "disagree", "failed"]
    model: str | None = None
    query: Query | None = None
    differences: tuple[str, ...] = ()
    error: str | None = None


class RunTrace(Record):
    schema_version: str = "1.0"
    prompt_version: str = PROMPT_VERSION
    # Defaults reproduce the original (v1) protocol, so archived traces still validate.
    abstain_stage: AbstainStage = "plan"
    tool_selection: ToolSelection = "model"
    plan_abstained: bool | None = None
    question_check_mode: QuestionCheckMode = "record"
    question_check: QuestionCheck | None = None
    # Defaults keep traces saved before the second reading existed valid.
    second_reading_mode: SecondReadingMode = "off"
    second_reading: SecondReading | None = None
    # Defaults keep traces saved before the direct answer mode existed valid.
    answer_mode: AnswerMode = "tool"
    direct_answer: DirectAnswer | None = None
    run_id: str = Field(default_factory=lambda: uuid4().hex)
    runtime_case: RuntimeCase
    query_source: str
    model_mode: str
    generation_config: GenerationConfig | None = None
    numeric_tolerance: float
    sign_tolerance: float
    query: Query | None = None
    plan: Proposal | None = None
    final_proposal: Proposal | None = None
    tool_request: ToolRequest | None = None
    tool_result: ToolResult | None = None
    tool_executed: bool = False
    calls: tuple[LLMCall, ...] = ()
    verdict: Verdict
    failure_stage: str | None = None
    latency_seconds: float
    input_tokens: int | None = None
    output_tokens: int | None = None


def compare_readings(first: Query, second: Query, model: str | None = None) -> SecondReading:
    """Compare two readings of the same question on the fields that change the answer."""
    differences = tuple(f for f in READING_FIELDS if getattr(first, f) != getattr(second, f))
    return SecondReading(
        status="disagree" if differences else "agree",
        model=model,
        query=second,
        differences=differences,
    )


class CausalBridge:
    def __init__(
        self,
        model: JSONModel,
        backend: ToolBackend,
        *,
        numeric_tolerance=1e-3,
        sign_tolerance=1e-9,
        model_mode="live",
        prompt_version: str = PROMPT_VERSION,
        abstain_stage: AbstainStage = "plan",
        tool_selection: ToolSelection = "model",
        question_check: QuestionCheckMode = "record",
        second_reading: SecondReadingMode = "off",
        second_reader: JSONModel | None = None,
        answer_mode: AnswerMode = "tool",
    ):
        """Run settings.

        prompt_version: "1.0" (original) or "2.0" (Track A fix).
        abstain_stage: "plan" stops as soon as the planner abstains (original protocol);
            "after_check" ignores a planning-stage abstention, runs the evidence check and
            the tool, and lets the interpretation step decide. The deterministic evidence
            check still abstains on missing evidence in both modes.
        tool_selection: "model" lets the LLM plan the tool (original); "canonical" skips
            the planning call and uses the fixed question_type -> tool table (ablation O2).
        question_check: compares the parsed query with the original question wording
            (Fix 3). "record" (default) saves the result in the trace and changes nothing;
            "enforce" abstains as soon as the parse contradicts the question. Unrecognised
            wording never blocks.
        second_reading: reads the question a second time in a separate call and compares
            the two readings. "off" (default) skips it; "record" saves the result only;
            "enforce" abstains when the readings disagree. The second reading always uses
            the fixed v2 question prompt, whatever prompt_version is, so a weak main prompt
            is still checked. A failed second call never blocks. Skipped when the query is
            supplied (gold queries).
        second_reader: the model for the second reading; defaults to the main model.
        answer_mode: "tool" (default) is the full pipeline. "direct" is the model-alone
            baseline: one call reads the question and answers it from the visible evidence,
            with no tool and no code evidence check. The answer is released with status
            "unchecked". The question check is still recorded. Direct mode cannot be
            combined with code tool selection, enforced checks or a second reading.
        """
        import math

        if any(not math.isfinite(t) or t < 0 for t in (numeric_tolerance, sign_tolerance)):
            raise ValueError("Tolerances must be finite and nonnegative")
        self.model, self.backend = model, backend
        self.numeric_tolerance, self.sign_tolerance = numeric_tolerance, sign_tolerance
        self.model_mode = model_mode
        self.prompt_version = check_prompt_version(prompt_version)
        if abstain_stage not in ("plan", "after_check"):
            raise ValueError("abstain_stage must be 'plan' or 'after_check'")
        if tool_selection not in ("model", "canonical"):
            raise ValueError("tool_selection must be 'model' or 'canonical'")
        if question_check not in ("record", "enforce"):
            raise ValueError("question_check must be 'record' or 'enforce'")
        self.abstain_stage, self.tool_selection = abstain_stage, tool_selection
        self.question_check = question_check
        if second_reading not in ("off", "record", "enforce"):
            raise ValueError("second_reading must be 'off', 'record' or 'enforce'")
        self.second_reading = second_reading
        self.second_reader = second_reader or model
        if answer_mode not in ("tool", "direct"):
            raise ValueError("answer_mode must be 'tool' or 'direct'")
        if answer_mode == "direct" and (
            tool_selection != "model" or question_check != "record" or second_reading != "off"
        ):
            raise ValueError(
                "answer_mode 'direct' runs no tool and no checks: use the default "
                "tool_selection, question_check='record' and second_reading='off'"
            )
        self.answer_mode = answer_mode

    def run(self, case: RuntimeCase, *, query: Query | None = None) -> RunTrace:
        if self.answer_mode == "direct" and query is not None:
            raise ValueError("answer_mode 'direct' reads the question itself; no query allowed")
        started = perf_counter()
        # Separate snapshot prevents callers mutating evidence during a run.
        case = RuntimeCase.model_validate_json(case.model_dump_json())
        calls = []
        state = dict(
            runtime_case=case,
            query_source="public_query_spec"
            if query
            else ("llm_direct" if self.answer_mode == "direct" else "llm_parser"),
            query=query,
            model_mode=self.model_mode,
            generation_config=getattr(self.model, "config", None),
            numeric_tolerance=self.numeric_tolerance,
            sign_tolerance=self.sign_tolerance,
            prompt_version=self.prompt_version,
            abstain_stage=self.abstain_stage,
            tool_selection=self.tool_selection,
            question_check_mode=self.question_check,
            second_reading_mode=self.second_reading,
            answer_mode=self.answer_mode,
        )
        version = self.prompt_version

        def finish(verdict, failure_stage=None):
            def total(field):
                values = [getattr(c.generation, field) if c.generation else None for c in calls]
                return sum(values) if values and all(v is not None for v in values) else None

            return RunTrace(
                **state,
                calls=tuple(calls),
                verdict=verdict,
                failure_stage=failure_stage,
                latency_seconds=perf_counter() - started,
                input_tokens=total("input_tokens"),
                output_tokens=total("output_tokens"),
            )

        def generate(stage, prompt, shape, model=None):
            schema = shape.model_json_schema()
            try:
                generation = (model or self.model).generate(prompt, schema)
                if generation.status != "complete":
                    raise GenerationFailure(generation)
            except Exception as exc:
                calls.append(
                    LLMCall(
                        stage=stage,
                        messages=tuple(prompt),
                        output_schema=schema,
                        generation=exc.generation if isinstance(exc, GenerationFailure) else None,
                        error=f"{type(exc).__name__}: {exc}",
                    )
                )
                raise RuntimeError("model_error") from exc
            calls.append(
                LLMCall(
                    stage=stage, messages=tuple(prompt), output_schema=schema, generation=generation
                )
            )
            return parse_json(generation.text, shape)

        def read_again(first: Query) -> SecondReading:
            name = getattr(getattr(self.second_reader, "config", None), "model", None)
            try:
                second = generate(
                    "second_reading", query_messages_v2(case), Query, self.second_reader
                )
                second.bind(case)
            except (RuntimeError, ValueError, ValidationError, TypeError) as exc:
                return SecondReading(status="failed", model=name, error=str(exc.__cause__ or exc))
            return compare_readings(first, second, name)

        def answer_directly():
            direct = generate("direct", direct_messages(case), DirectAnswer)
            state["direct_answer"] = direct
            state["query"] = direct.query
            direct.query.bind(case)
            state["question_check"] = check_question(case, direct.query)
            if direct.response_action == "abstain":
                return finish(
                    abstention(
                        "unsupported",
                        "model_abstention",
                        "The model abstained on its own; no tool or evidence check ran.",
                    )
                )
            if direct.answer is None:
                raise ValueError("The model chose to answer but gave no answer")
            return finish(
                Verdict(
                    status="unchecked",
                    response_action="answer",
                    reason_code="direct_answer_unchecked",
                    explanation="The model answered on its own; no tool ran and no code "
                    "checked the answer.",
                    answer=direct.answer,
                )
            )

        stage = "parse"
        try:
            if self.answer_mode == "direct":
                stage = "direct"
                return answer_directly()
            read_by_model = query is None
            if query is None:
                query = generate(stage, query_messages(case, version), Query)
                state["query"] = query
            query.bind(case)
            checked = check_question(case, query)
            state["question_check"] = checked
            if self.second_reading != "off" and read_by_model:
                stage = "second_reading"
                reread = read_again(query)
                state["second_reading"] = reread
                stage = "parse"
                if self.second_reading == "enforce" and reread.status == "disagree":
                    return finish(
                        abstention(
                            "wrong_operation",
                            "second_reading_disagrees",
                            "A second reading of the question gave a different query ("
                            + ", ".join(reread.differences)
                            + ").",
                        )
                    )
            if self.question_check == "enforce" and checked.status == "mismatch":
                return finish(
                    abstention(
                        "wrong_operation", checked.reason_code, EXPLANATION[checked.reason_code]
                    )
                )
            stage = "plan"
            if self.tool_selection == "canonical":
                plan = canonical_proposal(query)
            else:
                plan = generate(stage, plan_messages(case, query, version), Proposal)
            state["plan"] = plan
            state["plan_abstained"] = plan.response_action == "abstain"
            request = plan_request(query, plan, case)
            state["tool_request"] = request
            if plan.response_action == "abstain" and self.abstain_stage == "plan":
                return finish(
                    abstention(
                        "unsupported",
                        "model_abstention",
                        "The model abstained; evidence insufficiency has not been established.",
                    )
                )
            operation_error = check_operation(query, plan, request)
            if operation_error is not None:
                return finish(operation_error)
            missing = check_preconditions(request, case)
            if missing:
                return finish(
                    abstention(
                        "unsupported",
                        "missing_evidence",
                        "The selected operation's evidence requirements are not satisfied.",
                        missing,
                    )
                )
            stage = "execute"
            state["tool_executed"] = True
            try:
                result = ToolResult.model_validate(self.backend.execute(request, case))
            except Exception as exc:
                result = ToolResult(request=request, error=f"{type(exc).__name__}: {exc}")
            state["tool_result"] = result
            if result.error is not None:
                return finish(verify(query, plan, request, result, case), stage)
            stage = "interpret"
            shown_plan = plan
            if self.abstain_stage == "after_check" and plan.response_action == "abstain":
                # Present a neutral plan so the early abstention does not anchor the answer.
                shown_plan = plan.model_copy(
                    update={"response_action": "answer", "proposed_answer": None}
                )
            final = generate(
                stage, interpretation_messages(case, shown_plan, result, version), Proposal
            )
            state["final_proposal"] = final
            if (
                final.query != plan.query
                or final.requested_operation != plan.requested_operation
                or final.proposed_tool != plan.proposed_tool
            ):
                return finish(
                    abstention(
                        "execution_error",
                        "final_plan_changed",
                        "The model changed query roles or operations after tool execution.",
                    ),
                    stage,
                )
            return finish(
                verify(
                    query,
                    final,
                    request,
                    result,
                    case,
                    numeric_tolerance=self.numeric_tolerance,
                    sign_tolerance=self.sign_tolerance,
                )
            )
        except RuntimeError as exc:
            return finish(
                abstention(
                    "execution_error",
                    "model_error",
                    "Model generation failed: " + str(exc.__cause__ or exc),
                ),
                stage,
            )
        except (ValueError, ValidationError, TypeError) as exc:
            return finish(
                abstention(
                    "execution_error",
                    "structured_output_error",
                    "Query or structured output validation failed: " + str(exc),
                ),
                stage,
            )
