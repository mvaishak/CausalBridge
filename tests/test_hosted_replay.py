"""Exercise exactly the archive-only layout shipped to teammates, without credentials/network."""

import json
import shutil
import socket

import pytest

from causalbridge.evaluation.hosted_replay import ABLATION, CUE, Bundle, replay


@pytest.mark.parametrize(
    ("source", "kind", "n", "counts", "reused"),
    [
        (CUE, "cue", 85, {"correct": 79, "wrong": 2, "abstention": 4}, 16),
        (ABLATION, "ablation", 51, {"correct": 30, "abstention": 21}, 17),
    ],
)
def test_archive_only_replay_without_api(source, kind, n, counts, reused, tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    def forbidden(*args, **kwargs):
        raise AssertionError("Offline replay attempted network access")

    monkeypatch.setattr(socket, "socket", forbidden)
    for name in ["archive-manifest.json", "run-records.tar.gz"]:
        shutil.copy2(source / name, tmp_path / name)
    result = replay(tmp_path, kind)
    assert result["responses"] == n and result["counts"] == counts and result["reused"] == reused
    assert len(result["historical_metrics"]) == (10 if kind == "cue" else 0)


def test_archive_tamper_rejected_before_reading(tmp_path):
    (tmp_path / "run-records.tar.gz").write_bytes(b"changed")
    (tmp_path / "archive-manifest.json").write_text(
        json.dumps({"archive": "run-records.tar.gz", "sha256": "wrong"})
    )
    with pytest.raises(ValueError, match="Archive checksum mismatch"):
        Bundle(tmp_path)
