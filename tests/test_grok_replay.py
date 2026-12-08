"""The Grok publication must replay without keys or network, without changing GPT scores."""

import shutil
import socket

from causalbridge.evaluation.grok_replay import GROK, replay_grok


def test_grok_archive_replay_and_reuse_without_credentials(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("XAI_API_KEY", raising=False)

    def forbidden(*args, **kwargs):
        raise AssertionError("Offline Grok replay attempted network access")

    monkeypatch.setattr(socket, "socket", forbidden)
    for name in ["archive-manifest.json", "run-records.tar.gz"]:
        shutil.copy2(GROK / name, tmp_path / name)
    r = replay_grok(tmp_path)
    assert r["unique_experimental_calls"] == 119 and r["combined_reuses"] == 17
    index = {(m["experiment"], m["condition"]): m for m in r["metrics"]}
    assert index["cue", "correct_plain"]["counts"] == dict(
        correct=17, wrong=0, abstention=0, execution_failure=0
    )
    assert index["cue", "wrong_plain"]["counts"]["wrong"] == 17
    assert index["cue", "no_diagnostic"]["counts"] == dict(
        correct=6, wrong=6, abstention=5, execution_failure=0
    )
    assert index["ablation", "anonymous_measurements"]["counts"]["abstention"] == 17
    assert r["provider_reported_cost_usd"] == 0.10073605
    assert abs(r["provider_reported_cost_usd"] - r["cache_adjusted_estimate_usd"]) < 1e-10
    assert r["reasoning_tokens"] == 0
