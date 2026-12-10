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
