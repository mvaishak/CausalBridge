import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

from causalbridge.evaluation.anm_evidence_reliability import (
    load_arm,
    policy_action,
    prepare,
    score,
)
from causalbridge.evaluation.integration import IntegratedRunner
from causalbridge.llm.client import Generation

SACHS = Path("data/sachs-cd3cd28-v1")


def test_policy_uses_only_selected_direction_and_preserves_nonanswers():
    result = SimpleNamespace(status="ok", predicted_direction="B_to_A")
    checks = {
        "A_to_B": {"status": "ok", "pvalue_nominal": 0.001},
        "B_to_A": {"status": "ok", "pvalue_nominal": 0.026},
    }
    assert policy_action(result, checks, 0.025)[0] == "retain"
    checks["B_to_A"]["pvalue_nominal"] = 0.025
    assert policy_action(result, checks, 0.025)[0] == "withhold"
    checks["B_to_A"] = {"status": "unavailable"}
    assert policy_action(result, checks, 0.025) == ("retain", "assumption_check_unavailable")
    checks["B_to_A"] = {"status": "ok", "pvalue_nominal": float("nan")}
    with pytest.raises(ValueError, match="Invalid assumption"):
        policy_action(result, checks, 0.025)
    result.predicted_direction = None
    assert policy_action(result, {}, 0.025) == ("retain", "original_abstention")
    result.status = "error"
    assert policy_action(result, {}, 0.025) == ("retain", "anm_execution_failure")


def test_runtime_only_preparation_and_native_runner_handoff(tmp_path):
    suite, bundle = tmp_path / "suite", tmp_path / "bundle"
    shutil.copytree(SACHS / "runtime", suite / "runtime")
    prepare(suite, bundle)  # A source with no evaluator directory is sufficient.
    arms = {name: load_arm(suite, bundle, name) for name in ("unchanged", "assessed")}
    raw, assessed = next(
        (raw, assessed)
        for raw, assessed in zip(*arms.values(), strict=True)
        if assessed.evidence.package == "E3"
    )
    assert raw.evidence.method_result is not None
    assert assessed.evidence.method_result is None
    assert assessed.method_request is None
    assert raw.evidence.display_sample_digest == assessed.evidence.display_sample_digest

    class FixtureModel:
        def __init__(self, expected):
            self.expected = expected

        def generate(self, messages, schema):
            content = json.loads(messages[1]["content"])
            evidence = content["evidence"]
            assert evidence == self.expected.model_dump(mode="json")
            assert "pvalue_nominal" not in messages[1]["content"]
            method = evidence["method_result"]
            claims = (
                [
                    {
                        "type": "method_direction",
                        "evidence_ref": "method_result",
                        "direction": method["predicted_direction"],
                    }
                ]
                if method
                else []
            )
            return Generation(
                model="policy-fixture",
                text=json.dumps(
                    {
                        "case_id": content["case_id"],
                        "package_digest": content["package_digest"],
                        "predicted_direction": "A_to_B",
                        "abstained": False,
                        "claims": claims,
                    }
                ),
            )

    for package in (raw, assessed):
        runner = IntegratedRunner(
            tmp_path / package.evidence.package,
            model_identity="policy-fixture",
            identity_verified=True,
            model_mode="scripted_fixture",
        )
        output = runner.run([package], FixtureModel(package.evidence))
        assert output["new_model_calls"] == 2
        (checked,) = runner.replay_s2(output["manifest_id"])
        assert checked["check"]["status"] == "pass"

    shutil.copytree(SACHS / "evaluator", suite / "evaluator")
    metrics = score(suite, bundle, tmp_path / "results")
    assert metrics["arms"]["unchanged"]["coverage"]["denominator"] == 14
    assert (
        metrics["arms"]["assessed"]["coverage"]["numerator"]
        < metrics["arms"]["unchanged"]["coverage"]["numerator"]
    )
    (bundle / "assessed.json").write_text("{}")
    with pytest.raises(ValueError, match="digest mismatch"):
        load_arm(suite, bundle, "assessed")


def test_saved_attempt_reconstruction_uses_recorded_bandwidths(monkeypatch):
    """Force the cross-machine fallback on every saved Chambers attempt."""
    from causalbridge.discovery.anm import load_anm_artifacts
    from causalbridge.evaluation import anm_evidence_reliability as policy

    def mismatch(directory):
        raise ValueError("Frozen ANM score reconstruction mismatch")

    monkeypatch.setattr(policy, "reconstruct", mismatch)
    attempts = sorted(Path("artifacts/final-delivery/chambers-anm/anm").iterdir())
    assert len(attempts) == 14
    for directory in attempts:
        result = load_anm_artifacts(directory).result
        vectors, returned = policy.reconstruct_saved(directory)
        assert returned == result
        assert vectors["A_to_B"][3] == pytest.approx(result.score_ab, rel=1e-9, abs=1e-12)
        assert vectors["B_to_A"][3] == pytest.approx(result.score_ba, rel=1e-9, abs=1e-12)
