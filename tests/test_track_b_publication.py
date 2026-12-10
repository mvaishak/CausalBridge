"""Publication must preserve science, reject corruption and never overwrite originals."""

import io
import json
import tarfile

import pytest


def test_removes_only_encrypted_reasoning_and_records_original_identity():
    from causalbridge.evaluation.track_b_publication import sanitize_native

    body = {
        "id": "response-1",
        "output": [
            {"type": "reasoning", "encrypted_content": "opaque-ciphertext", "summary": []},
            {"type": "message", "content": [{"type": "output_text", "text": "unchanged"}]},
        ],
        "usage": {"input_tokens": 10, "output_tokens": 20},
    }
    original = json.dumps({"body": json.dumps(body), "request_id": "request-1"}).encode()
    published, omissions = sanitize_native(original)
    actual = json.loads(published)
    clean = json.loads(actual["body"])
    assert clean == {
        **body,
        "output": [
            {"type": "reasoning", "summary": []},
            body["output"][1],
        ],
    }
    assert actual["request_id"] == "request-1"
    assert omissions[0]["path"] == "body.output.0.encrypted_content"
    assert len(omissions[0]["sha256"]) == 64
    assert b"opaque-ciphertext" in original and b"opaque-ciphertext" not in published


def test_plain_native_bytes_are_not_reformatted():
    from causalbridge.evaluation.track_b_publication import sanitize_native

    data = b'{ "body": "{\\"output\\": []}", "request_id": "r" }\n'
    assert sanitize_native(data) == (data, [])


def test_archive_roundtrip_preserves_originals_and_rejects_tampering(tmp_path):
    from causalbridge.evaluation.track_b_publication import publish, unpack

    source = tmp_path / "repo"
    root = source / "artifacts/example/provider-native"
    root.mkdir(parents=True)
    original = json.dumps(
        {
            "body": json.dumps(
                {
                    "output": [{"encrypted_content": "opaque", "type": "reasoning"}],
                    "id": "r",
                }
            )
        }
    ).encode()
    (root / "one.json").write_bytes(original)
    (root.parent / "metrics.json").write_text('{"correct": 3}')
    destination = tmp_path / "publication"
    publish(source, ["artifacts/example"], destination)
    assert (root / "one.json").read_bytes() == original
    tree = tmp_path / "unpacked"
    ledger = unpack(destination, tree)
    assert (tree / "artifacts/example/metrics.json").read_text() == '{"correct": 3}'
    assert "artifacts/example/provider-native/one.json" in ledger["redactions"]
    with pytest.raises(FileExistsError):
        publish(source, ["artifacts/example"], destination)
    with pytest.raises(FileExistsError):
        unpack(destination, tree)
    archive = destination / "run-records.tar.gz"
    archive.write_bytes(archive.read_bytes() + b"tampered")
    with pytest.raises(ValueError, match="archive hash"):
        unpack(destination, tmp_path / "other")


def test_refuses_traversal_even_with_matching_outer_hash(tmp_path):
    import hashlib

    from causalbridge.evaluation.track_b_publication import unpack

    source = tmp_path / "publication"
    source.mkdir()
    archive = source / "run-records.tar.gz"
    with tarfile.open(archive, "w:gz") as stream:
        item = tarfile.TarInfo("../escaped")
        item.size = 4
        stream.addfile(item, io.BytesIO(b"oops"))
    (source / "archive-manifest.json").write_text(
        json.dumps(
            {
                "archive": "run-records.tar.gz",
                "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
            }
        )
    )
    with pytest.raises(ValueError, match="unsafe"):
        unpack(source, tmp_path / "tree")
    assert not (tmp_path / "escaped").exists()


def test_published_replay_restores_frozen_sources_and_reproduces_saved_checks(tmp_path):
    from pathlib import Path

    from causalbridge.evaluation.track_b_publication import replay

    repository = Path(__file__).resolve().parents[1]
    result = replay(
        repository,
        repository / "artifacts/track-b-publication-20261209-01",
        tmp_path / "result",
    )
    assert result["baseline_response_cells"] == 196
    assert result["checker_unique_checks"] == 113
    assert result["baseline_reproduced"] and result["routing_reproduced"]
    assert result["checker_outputs_byte_identical"]
    assert result["new_api_calls"] == result["new_anm_fits"] == 0


def test_alternate_archive_must_match_trusted_checkout_before_replay(tmp_path):
    import hashlib
    import shutil
    from pathlib import Path

    from causalbridge.evaluation.track_b_publication import replay

    repository = Path(__file__).resolve().parents[1]
    alternate = tmp_path / "alternate"
    shutil.copytree(repository / "artifacts/track-b-publication-20261209-01", alternate)
    archive = alternate / "run-records.tar.gz"
    archive.write_bytes(archive.read_bytes() + b"different-archive-bytes")
    own_manifest = json.loads((alternate / "archive-manifest.json").read_text())
    own_manifest["sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
    (alternate / "archive-manifest.json").write_text(json.dumps(own_manifest))
    with pytest.raises(ValueError, match="trusted archive"):
        replay(repository, alternate, tmp_path / "result")


def test_routing_metrics_derive_screening_and_selection_from_baseline_actions():
    from causalbridge.evaluation.track_b_publication import routing_metrics

    rows = []
    for cid, stratum, reference, directions, failures in [
        ("a", "arrows", "A_to_B", ("A_to_B", "B_to_A", "A_to_B"), (False, False, False)),
        ("b", "controls", "no_direction", ("B_to_A", None, "B_to_A"), (False, False, False)),
        ("c", "arrows", "B_to_A", ("A_to_B", "B_to_A", None), (False, False, True)),
    ]:
        for baseline, direction, failure in zip(
            ("ANM", "E3", "E4"), directions, failures, strict=True
        ):
            rows.append(
                dict(
                    case_id=cid,
                    stratum=stratum,
                    reference=reference,
                    scored=True,
                    baseline=baseline,
                    direction=direction,
                    failure=failure,
                )
            )
    actual = routing_metrics(rows, {"a": "withhold", "b": "withhold", "c": "retain"})
    routed = next(
        r for r in actual if r["stratum"] == "arrows" and r["condition"] == "cached_policy"
    )
    assert routed == dict(
        stratum="arrows",
        condition="cached_policy",
        n=2,
        correct=0,
        wrong=1,
        abstained=0,
        correct_control_abstentions=0,
        failures=1,
        policy_abstentions=0,
        correct_yield=0.0,
        wrong_yield=0.5,
        coverage=0.5,
        selective_accuracy=0.0,
        control_violations=0,
    )
    screened = next(
        r for r in actual if r["stratum"] == "arrows" and r["condition"] == "screened_ANM"
    )
    assert (
        screened["correct"],
        screened["wrong"],
        screened["abstained"],
        screened["policy_abstentions"],
    ) == (0, 1, 1, 1)
    control = next(
        r for r in actual if r["stratum"] == "controls" and r["condition"] == "screened_ANM"
    )
    assert control["control_violations"] == 0
    assert control["policy_abstentions"] == control["correct_control_abstentions"] == 1
