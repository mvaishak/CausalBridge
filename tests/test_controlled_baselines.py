"""Full baseline completion must preserve pilot failures and charge only new cells."""

import json
from pathlib import Path

import httpx
import pytest


@pytest.fixture
def pilot_root(tmp_path, monkeypatch):
    from causalbridge.evaluation import controlled_pilot as pilot
    from causalbridge.evaluation.track_b_publication import PILOT, original_identity, unpack

    repository = Path(__file__).resolve().parents[1]
    tree = (tmp_path / "published").resolve()
    ledger = unpack(repository / "artifacts/track-b-publication-20261209-01", tree)
    real_hash = pilot.file_hash

    def identity(path):
        path = Path(path).resolve()
        if path.is_relative_to(tree):
            return original_identity(tree, ledger, path.relative_to(tree).as_posix())
        return real_hash(path)

    monkeypatch.setattr(pilot, "file_hash", identity)
    return tree / PILOT


def test_pilot_reuse_verifies_raw_model_failure(pilot_root):
    from causalbridge.evaluation import controlled_baselines as full

    audit = full.audit_pilot(pilot_root)
    assert audit["reusable_predictions"] == 20
    assert audit["c03_failure_origin"] == "model_generated_invalid_binding"
    assert audit["pilot_charge_usd"] == pytest.approx(0.0131182)


def test_full_execution_skips_pilot_and_never_scores_stress_cases(
    tmp_path, monkeypatch, pilot_root
):
    from causalbridge.evaluation import controlled_baselines as full
    from causalbridge.evaluation import controlled_pilot as pilot

    root = tmp_path / "full-fixture"
    old = pilot_root
    full.prepare(root, old)
    requests = pilot.read(root / "requests.json")
    copied = {p.stem for p in (old / "predictions").glob("*.json")}
    remaining = [r for r in requests if r["trial_id"] not in copied]
    assert len(requests) == 196 and len(remaining) == 176
    for trial in copied:
        assert (root / "predictions" / (trial + ".json")).read_bytes() == (
            old / "predictions" / (trial + ".json")
        ).read_bytes()
    assert len(list((root / "anm").iterdir())) == 98
    assert sum(c["scored"] for c in pilot.read(root / "evaluator.json")) == 96
    key = tmp_path / ".env"
    key.write_text("OPENAI_API_KEY=test-only\n")
    sent = []

    def handler(req):
        body = json.loads(req.content)
        assert body["input"] == remaining[len(sent)]["messages"]
        sent.append(body)
        user = json.loads(body["input"][1]["content"])
        pred = dict(
            case_id=user["case_id"],
            package_digest=user["package_digest"],
            predicted_direction=None,
            abstained=True,
            reason_code="fixture",
            claims=[],
        )
        return httpx.Response(
            200,
            json=dict(
                model="gpt-5.6-luna",
                status="completed",
                output_text=json.dumps(pred),
                usage=dict(input_tokens=100, output_tokens=20),
            ),
        )

    real = full.ResponsesAdapter
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        monkeypatch.setattr(full, "ResponsesAdapter", lambda **kw: real(client=client, **kw))
        summary = full.execute(root, key)
    assert len(sent) == 176 and summary["new_calls"] == 176 and summary["total_calls"] == 196
    assert summary["total_charge_usd"] == pytest.approx(0.0131182 + 176 * 0.000044)
    assert summary["failures"] == 1
    rows = pilot.read(root / "case-results.json")
    assert len(rows) == 294 and sum(r["scored"] for r in rows) == 288
    assert len(pilot.read(root / "stress-results.json")) == 6
    assert all(m["stratum"] != "chambers_stress" for m in pilot.read(root / "metrics.json"))
    preserved = pilot.read(root / "predictions/D4001-E4.json")
    assert preserved["failure_stage"] == "binding"
    with pytest.raises(FileExistsError):
        full.execute(root, key)
