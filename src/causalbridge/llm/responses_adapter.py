"""Minimal OpenAI Responses adapter for the frozen Ollama-shaped cue protocol."""

from __future__ import annotations

import json
import os
import shlex
import time
from pathlib import Path
from typing import Any

import httpx

from causalbridge.llm.api_client import APIRequestError, redact

INPUT_USD_PER_MTOK = 0.20
OUTPUT_USD_PER_MTOK = 1.20


class BudgetExceeded(RuntimeError):
    pass


def load_project_key(path: Path, key_env: str = "OPENAI_API_KEY") -> None:
    """Override the inherited key explicitly, without executing .env as shell code."""
    try:
        values = []
        for line in path.read_text().splitlines():
            name, sep, value = line.strip().removeprefix("export ").partition("=")
            if sep and name.strip() == key_env:
                parts = shlex.split(value, comments=True)
                if len(parts) != 1 or not parts[0].strip():
                    raise ValueError
                values.append(parts[0])
        if len(values) != 1:
            raise ValueError
    except (OSError, ValueError):
        raise APIRequestError("invalid_project_key") from None
    os.environ[key_env] = values[0]


class ResponsesAdapter:
    def __init__(
        self,
        *,
        model: str,
        reasoning_effort: str = "low",
        budget_usd: float = 0.15,
        client: httpx.Client | None = None,
        artifact_dir: Path | None = None,
    ):
        self.model = model
        self.reasoning_effort = reasoning_effort
        self.budget_usd = budget_usd
        self.spent_usd = 0.0
        self.calls = 0
        self.client = client
        self.artifact_dir = artifact_dir
        self.attempts = 0
        self._blocked = False

    @staticmethod
    def payload(frozen: dict[str, Any], model: str, reasoning_effort: str) -> dict[str, Any]:
        schema = frozen["format"]
        return {
            "model": model,
            "input": frozen["messages"],
            "reasoning": {"effort": reasoning_effort},
            "max_output_tokens": frozen["options"]["num_predict"],
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "cue_decision_v3",
                    "strict": True,
                    "schema": schema,
                }
            },
        }

    def generate(self, frozen: dict[str, Any]) -> dict[str, Any]:
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not key:
            raise APIRequestError("missing_api_key")
        body = self.payload(frozen, self.model, self.reasoning_effort)
        reserve = (
            (len(json.dumps(body).encode("utf-8")) + 512) * INPUT_USD_PER_MTOK
            + body["max_output_tokens"] * OUTPUT_USD_PER_MTOK
        ) / 1_000_000
        if self._blocked or self.spent_usd + reserve > self.budget_usd:
            raise BudgetExceeded("Unknown cost or next reserve exceeds approved budget")
        self.attempts += 1
        destination = None
        if self.artifact_dir is not None:
            self.artifact_dir.mkdir(parents=True, exist_ok=True)
            destination = self.artifact_dir / f"attempt-{self.attempts:02d}.json"
            if destination.exists():
                self._blocked = True
                raise APIRequestError("attempt_already_saved")

        def save(evidence):
            if destination is not None:
                with destination.open("x") as stream:
                    stream.write(redact(json.dumps(evidence, indent=2), key))

        own = self.client is None
        client = self.client or httpx.Client(timeout=900, trust_env=False)
        started = time.perf_counter()
        try:
            response = client.post(
                "https://api.openai.com/v1/responses",
                json=body,
                headers={"Authorization": f"Bearer {key}"},
            )
        except httpx.HTTPError as exc:
            self._blocked = True
            save({"request": body, "error_type": type(exc).__name__, "usage_unknown": True})
            raise APIRequestError("transport_error", type(exc).__name__) from None
        finally:
            if own:
                client.close()
        save(
            {
                "http_status": response.status_code,
                "request_id": response.headers.get("x-request-id"),
                "body": response.text,
                "request": body,
            }
        )
        if response.status_code != 200:
            raise APIRequestError(f"http_{response.status_code}") from None
        try:
            final = json.loads(redact(response.text, key))
            usage = final["usage"]
            inp, out = usage["input_tokens"], usage["output_tokens"]
            if any(type(t) is not int or t < 0 for t in (inp, out)):
                raise ValueError
        except (ValueError, TypeError, KeyError):
            self._blocked = True
            raise APIRequestError("invalid_response_or_usage") from None
        cost = (inp * INPUT_USD_PER_MTOK + out * OUTPUT_USD_PER_MTOK) / 1_000_000
        self.spent_usd += cost
        self.calls += 1
        served_model = final.get("model", "")
        if not isinstance(served_model, str) or (
            served_model != self.model and not served_model.startswith(self.model + "-")
        ):
            raise APIRequestError("response_model_mismatch")
        output_text = final.get("output_text")
        if not isinstance(output_text, str):
            output_text = "".join(
                part.get("text", "")
                for item in final.get("output", [])
                for part in item.get("content", [])
                if part.get("type") == "output_text"
            )
        if final.get("status") != "completed" or not output_text:
            raise APIRequestError("incomplete_response")
        normalized = {
            "model": self.model,
            "served_model": served_model,
            "done": True,
            "done_reason": "stop",
            "message": {"content": output_text, "thinking": ""},
            "prompt_eval_count": inp,
            "eval_count": out,
            "provider": "openai-responses",
            "provider_response_id": final.get("id"),
            "reasoning_effort": self.reasoning_effort,
            "usage": usage,
            "estimated_cost_usd": cost,
            "latency_seconds": time.perf_counter() - started,
        }
        return {"http_status": 200, "body": json.dumps(normalized, sort_keys=True)}
