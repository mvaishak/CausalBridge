"""Pilot boundary tests: mapping, scoring, delivery and strict Responses transport."""

import json
from pathlib import Path

import httpx
import pytest

from causalbridge.evaluation import scoring
from causalbridge.llm import responses_adapter


def test_controls_do_not_turn_failures_into_correct_abstentions():
    rows = [
        dict(reference="A_to_B", direction="A_to_B", failure=False),
        dict(reference="A_to_B", direction=None, failure=False),
        dict(reference="no_direction", direction=None, failure=False),
        dict(reference="no_direction", direction="B_to_A", failure=False),
        dict(reference="no_direction", direction=None, failure=True),
    ]
    assert hasattr(scoring, "score_controlled")
    out = scoring.score_controlled(rows)
    assert out["case_count"] == 5
    assert out["correct_count"] == 1 and out["wrong_count"] == 1
    assert out["correct_abstention_count"] == 1 and out["failure_count"] == 1
    assert out["coverage"] == 2 / 5 and out["selective_accuracy"] == 1 / 2
    assert out["correct_yield"] == 1 / 5 and out["wrong_yield"] == 1 / 5


@pytest.mark.parametrize(
    "generation_to_runtime, runtime_to_ab, expected",
    [
        ((0, 1), (0, 1), "A_to_B"),
        ((0, 1), (1, 0), "B_to_A"),
        ((1, 0), (0, 1), "B_to_A"),
        ((1, 0), (1, 0), "A_to_B"),
    ],
)
def test_full_mapping_chain(generation_to_runtime, runtime_to_ab, expected):
    from causalbridge.evaluation import controlled_pilot as pilot

    runtime_cause = generation_to_runtime.index(0)
    reference = "first_to_second" if runtime_cause == 0 else "second_to_first"
    assert pilot.reference_ab(reference, runtime_to_ab) == expected


def test_native_responses_preserves_prompt_and_strict_claims_schema(monkeypatch, tmp_path):
    from causalbridge.discovery.schemas import DirectionPrediction

    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    seen = []

    def handler(req):
        body = json.loads(req.content)
        seen.append(body)
        return httpx.Response(
            200,
            json=dict(
                id="resp_test",
                model="gpt-5.6-luna",
                status="completed",
                output_text="{}",
                usage=dict(input_tokens=123, output_tokens=45),
            ),
        )

    assert hasattr(responses_adapter, "NativeResponsesModel")
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        transport = responses_adapter.ResponsesAdapter(
            model="gpt-5.6-luna",
            client=client,
            budget_usd=2,
            artifact_dir=tmp_path,
        )
        model = responses_adapter.NativeResponsesModel(transport)
        messages = [dict(role="system", content="fixed prompt")]
        gen = model.generate(messages, DirectionPrediction.model_json_schema())
    assert seen[0]["input"] == messages
    assert seen[0]["reasoning"] == {"effort": "low"}
    schema = seen[0]["text"]["format"]["schema"]

    def check(value):
        if isinstance(value, dict):
            if value.get("type") == "object":
                assert set(value["required"]) == set(value["properties"])
                assert value["additionalProperties"] is False
            assert "default" not in value
            assert "prefixItems" not in value
            if value.get("type") == "array":
                assert "items" in value
            for v in value.values():
                check(v)
        elif isinstance(value, list):
            for v in value:
                check(v)

    check(schema)
    assert gen.text == "{}" and gen.input_tokens == 123 and gen.output_tokens == 45
    assert (tmp_path / "attempt-01.json").exists()


def test_frozen_e3_e4_are_matched_and_evaluator_free():
    from causalbridge.discovery.controlled import load_runtime
    from causalbridge.discovery.evidence import select_pair
    from causalbridge.evaluation import controlled_pilot as pilot
    from causalbridge.evaluation.controlled_anm_check import frozen_settings

    _, pairs, _ = load_runtime(Path("data/controlled-mechanisms-v1"))
    selected = select_pair(pairs[0], frozen_settings()[0])
    receipt = pilot.mapping_receipt(selected)
    assert receipt["selection_to_ab"] == list(selected.selection.column_order)
    assert receipt["source_digest"] == selected.selection.source_digest
    # A method-free package must never acquire evaluator-only fields.
    assert not any(k in json.dumps(receipt) for k in ["expected_anm", "label_reason"])


def test_pilot_freeze_delivery_capture_and_failure_accounting(tmp_path, monkeypatch):
    from causalbridge.discovery.schemas import DirectionEvidence
    from causalbridge.evaluation import controlled_pilot as pilot

    root = tmp_path / "offline-fixture"
    pilot.prepare(root)
    reqs = pilot.read(root / "requests.json")
    labels = pilot.read(root / "evaluator.json")
    assert len(reqs) == 20 and len(labels) == 10
    assert sum(c["scored"] for c in pilot.read(root / "roster.json")) == 96
    # Native verified result and exact selection are present for subsequent replay.
    for cid in {r["case_id"] for r in reqs}:
        packages = pilot.read(root / "packages" / (cid + ".json"))
        assert len(packages) == 4
        pilot.validate_evidence(
            DirectionEvidence.model_validate(packages[2]["evidence"]),
            DirectionEvidence.model_validate(packages[3]["evidence"]),
        )
    key = tmp_path / ".env"
    key.write_text("OPENAI_API_KEY=test-only\n")
    sent = []

    def handler(req):
        body = json.loads(req.content)
        assert body["input"] == reqs[len(sent)]["messages"]
        sent.append(body)
        user = json.loads(body["input"][1]["content"])
        pred = dict(
            case_id=user["case_id"],
            package_digest=user["package_digest"],
            predicted_direction=None,
            abstained=True,
            reason_code="uncertain",
            claims=[],
        )
        # One otherwise valid output has a broken binding. It must be a failure,
        # never a successful control abstention and never repaired by a checker.
        if len(sent) == 1:
            pred["package_digest"] = "sha256:" + "0" * 64
        return httpx.Response(
            200,
            json=dict(
                id=f"resp_{len(sent)}",
                model="gpt-5.6-luna",
                status="completed",
                output_text=json.dumps(pred),
                usage=dict(input_tokens=100, output_tokens=20),
            ),
        )

    real_class = pilot.ResponsesAdapter
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        monkeypatch.setattr(pilot, "ResponsesAdapter", lambda **kw: real_class(client=client, **kw))
        result = pilot.execute(root, key)
    assert result["pilot_complete"] is True and result["failures"] == 1
    assert len(sent) == 20 and len(list((root / "predictions").glob("*.json"))) == 20
    assert len(list((root / "provider-native").glob("*.json"))) == 20
    assert result["token_cost_usd"] == pytest.approx(0.00088)
    failed = [r for r in pilot.read(root / "case-results.json") if r["failure"]]
    assert len(failed) == 1 and failed[0]["direction"] is None
    first = pilot.read(root / "predictions" / (reqs[0]["trial_id"] + ".json"))
    assert first["failure_stage"] == "binding"
    assert not list(root.rglob("*checker*"))
    with pytest.raises(FileExistsError, match="already attempted"):
        pilot.execute(root, key)
    # A changed input must block execution, including when it remains valid JSON.
    (root / "requests.json").write_text(json.dumps(reqs) + "\n")
    with pytest.raises(ValueError, match="Frozen input modified"):
        pilot.verify(root)


def test_changed_numeric_evidence_is_not_a_matched_e4(tmp_path):
    from causalbridge.discovery.controlled import load_runtime
    from causalbridge.discovery.evidence import select_pair
    from causalbridge.evaluation import controlled_pilot as pilot
    from causalbridge.evaluation.controlled_anm_check import frozen_settings
    from causalbridge.evaluation.integration import build_native_packages

    spec, config = frozen_settings()
    _, pairs, _ = load_runtime(Path("data/controlled-mechanisms-v1"))
    packages = build_native_packages(select_pair(pairs[0], spec), tmp_path / "anm", config)
    e3, e4 = packages[2].evidence, packages[3].evidence
    bad = e4.model_copy(update={"display_rows": tuple(reversed(e4.display_rows))})
    with pytest.raises(ValueError, match="non-method evidence differs"):
        pilot.validate_evidence(e3, bad)


@pytest.mark.parametrize(
    "row",
    [
        dict(reference="no_direction", direction="A_to_B", failure=True),
        dict(reference="unknown", direction=None, failure=False),
        dict(reference="A_to_B", direction=None, failure="false"),
    ],
)
def test_invalid_scoring_rows_are_rejected(row):
    with pytest.raises(ValueError):
        scoring.score_controlled([row])
