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
CACHED_INPUT_USD_PER_MTOK = 0.02
CACHE_WRITE_30M_USD_PER_MTOK = 0.25
CACHE_WRITE_12H_USD_PER_MTOK = 0.50
# Pre-flight estimates charge every input byte at the highest input-category rate.
MAX_INPUT_USD_PER_MTOK = CACHE_WRITE_12H_USD_PER_MTOK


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


def responses_usage_cost(usage: dict) -> float:
    """Charge disjoint input categories; inclusive output already contains reasoning."""
    details = usage.get("input_tokens_details") or {}
    writes = details.get("cache_write_tokens_details") or {}
    values = (
        usage["input_tokens"],
        usage["output_tokens"],
        details.get("cached_tokens", 0),
        details.get("cache_write_tokens", 0),
        writes.get("ttl_30m_tokens", 0),
        writes.get("ttl_12h_tokens", 0),
    )
    if any(type(value) is not int or value < 0 for value in values):
        raise ValueError("Invalid usage token count")
    inp, out, cached, written, short, long = values
    if cached + written > inp or short + long != written:
        raise ValueError("Inconsistent cache usage")
    regular = inp - cached - written
    return (
        regular * INPUT_USD_PER_MTOK
        + cached * CACHED_INPUT_USD_PER_MTOK
        + short * CACHE_WRITE_30M_USD_PER_MTOK
        + long * CACHE_WRITE_12H_USD_PER_MTOK
        + out * OUTPUT_USD_PER_MTOK
    ) / 1_000_000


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
            (len(json.dumps(body).encode("utf-8")) + 512) * MAX_INPUT_USD_PER_MTOK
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
            cost = responses_usage_cost(usage)
        except (ValueError, TypeError, KeyError):
            self._blocked = True
            raise APIRequestError("invalid_response_or_usage") from None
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


def strict_response_schema(schema):
    """Keep local semantics while requiring explicit values for optional fields."""
    from copy import deepcopy

    result = deepcopy(schema)

    def visit(value):
        if isinstance(value, dict):
            value.pop("default", None)
            # Responses uses anyOf, while Pydantic emits oneOf for tagged claims.
            if "oneOf" in value:
                value["anyOf"] = value.pop("oneOf")
            value.pop("discriminator", None)
            if "prefixItems" in value:
                items = value.pop("prefixItems")
                if not items or any(item != items[0] for item in items):
                    raise ValueError("Only homogeneous tuples supported by Responses bridge")
                value["items"] = items[0]
            if value.get("type") == "object":
                value["required"] = list(value.get("properties", {}))
                value["additionalProperties"] = False
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(result)
    return result


class NativeResponsesModel:
    """Thin JSONModel bridge to the existing budgeted, archived Responses transport."""

    def __init__(self, transport: ResponsesAdapter, max_output_tokens: int = 4096):
        self.transport = transport
        self.max_output_tokens = max_output_tokens

    def generate(self, messages, schema):
        from causalbridge.llm.client import Generation

        raw = self.transport.generate(
            dict(
                messages=messages,
                format=strict_response_schema(schema),
                options={"num_predict": self.max_output_tokens},
            )
        )
        body = json.loads(raw["body"])
        return Generation(
            text=body["message"]["content"],
            model=body["served_model"],
            input_tokens=body["prompt_eval_count"],
            output_tokens=body["eval_count"],
            latency_seconds=body["latency_seconds"],
            raw_response=raw["body"],
        )
