"""Hosted-model client for OpenAI-compatible chat-completions APIs (OpenAI, xAI).

``APIModel`` satisfies the same ``JSONModel`` protocol as ``OllamaModel``: one logical
request per ``generate`` call, the caller's JSON schema sent as structured output, and the
same ``Generation`` record and failure rules. Callers (Track A pipeline, Track B
predictor and runners) need no changes.

Secrets: the API key is read from the environment variable named by ``api_key_env`` at
send time only. It is never stored in the config, a ``Generation``, an exception message,
or any saved file. Every string this module returns or raises is passed through
``redact``.

Retries: transport-only. Connection errors, timeouts and HTTP 429/5xx are retried up to
``max_transport_retries`` times; every attempt is logged in ``raw_response``. A completed
HTTP 200 response is never re-sent, even when it is truncated or refused: those are
research outcomes, not transport faults.

Spend: ``SpendTracker`` adds up estimated cost and calls after each response and prints
*soft reminders* to stderr when ``cost_reminder_usd`` (50%, 80%, 100%, then every further
multiple) or ``calls_reminder`` (every multiple) is crossed. Reminders never block a call
or interrupt a run; provider-side key limits are the hard cap.
"""

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from time import perf_counter
from typing import Any, Literal

import httpx
from pydantic import Field, StrictBool, model_validator

from causalbridge.llm.client import Generation, GenerationFailure, ModelConfig, OllamaModel
from causalbridge.schemas import Record

PROVIDERS: dict[str, dict[str, str]] = {
    "openai": {"base_url": "https://api.openai.com/v1", "api_key_env": "OPENAI_API_KEY"},
    "xai": {"base_url": "https://api.x.ai/v1", "api_key_env": "XAI_API_KEY"},
}
RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})
SCHEMA_NAME = "causalbridge_output"
# Key-shaped tokens only: a word boundary before the prefix and a long token body, so
# ordinary words in model output ("risk-adjusted", "task-dependent") stay intact. The
# exact loaded key is always removed separately, whatever its shape.
_KEY_PATTERNS = (
    re.compile(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_\-*.]{16,}"),
    re.compile(r"(?<![A-Za-z0-9])xai-[A-Za-z0-9_\-*.]{16,}"),
    re.compile(r"\bBearer\s+[A-Za-z0-9_\-.]{16,}"),
)


def redact(text: str, *secrets: str | None) -> str:
    """Remove API-key-like substrings and the exact values of ``secrets``."""
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[REDACTED]")
    for pattern in _KEY_PATTERNS:
        text = pattern.sub("[REDACTED]", text)
    return text


class APIRequestError(RuntimeError):
    """A request failed before a usable response existed. The message is key-free."""

    def __init__(self, code: str, detail: str = ""):
        self.code = code
        super().__init__(code + (f": {detail}" if detail else ""))


class APIModelConfig(Record):
    provider: Literal["openai", "xai"]
    model: str = Field(min_length=1)
    base_url: str = ""
    api_key_env: str = ""
    timeout_seconds: float = Field(default=300, gt=0)
    temperature: float | None = Field(default=0, ge=0, le=2)
    seed: int | None = 261
    max_output_tokens: int = Field(default=4096, gt=0)
    reasoning_effort: Literal["minimal", "low", "medium", "high"] | None = None
    strict_schema: StrictBool = False
    max_transport_retries: int = Field(default=2, ge=0, le=5)
    calls_reminder: int | None = Field(default=None, gt=0)
    cost_reminder_usd: float | None = Field(default=2.0, gt=0)
    input_usd_per_mtok: float | None = Field(default=None, ge=0)
    output_usd_per_mtok: float | None = Field(default=None, ge=0)
    price_source: str | None = None

    @model_validator(mode="before")
    @classmethod
    def _provider_defaults(cls, data: Any) -> Any:
        if isinstance(data, dict) and data.get("provider") in PROVIDERS:
            data = dict(data)
            preset = PROVIDERS[data["provider"]]
            for field in ("base_url", "api_key_env"):
                if not data.get(field):
                    data[field] = preset[field]
        return data

    @model_validator(mode="after")
    def _consistent(self):
        if not self.base_url.startswith("https://"):
            raise ValueError("base_url must use https")
        if self.reasoning_effort is not None and self.temperature is not None:
            raise ValueError(
                "Reasoning models reject temperature; set temperature to null "
                "when reasoning_effort is set"
            )
        if self.cost_reminder_usd is not None and (
            self.input_usd_per_mtok is None or self.output_usd_per_mtok is None
        ):
            raise ValueError(
                "cost_reminder_usd needs input_usd_per_mtok and output_usd_per_mtok "
                "(copy them from the provider's pricing page), or set cost_reminder_usd to null"
            )
        return self


def billed_output_tokens(usage: dict, provider: str) -> int | None:
    """Include separately reported xAI reasoning without double-counting inclusive totals."""
    completion = usage.get("completion_tokens")
    if completion is None or provider != "xai":
        return completion
    reasoning = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
    if reasoning and usage.get("total_tokens") != (usage.get("prompt_tokens") or 0) + completion:
        return completion + reasoning
    return completion


def usd(amount: float) -> str:
    return f"${amount:.2f}" if amount >= 0.1 else f"${amount:.4f}"


class SpendTracker:
    """Per-model-instance spend tracking with soft reminders; never blocks a call."""

    COST_FRACTIONS = (0.5, 0.8, 1.0)

    def __init__(self, config: APIModelConfig, *, stream=None):
        self.config = config
        self.calls = 0
        self.spent_usd = 0.0
        self.reminders: list[str] = []
        self._cost_step = 0
        self._stream = stream

    def cost(self, input_tokens: float, output_tokens: float) -> float:
        c = self.config
        if c.input_usd_per_mtok is None or c.output_usd_per_mtok is None:
            return 0.0
        return (input_tokens * c.input_usd_per_mtok + output_tokens * c.output_usd_per_mtok) / 1e6

    def _cost_threshold(self, step: int) -> float:
        fractions = self.COST_FRACTIONS
        factor = fractions[step] if step < len(fractions) else step - len(fractions) + 2
        return factor * self.config.cost_reminder_usd

    def _remind(self, text: str) -> None:
        message = f"causalbridge: spend reminder ({self.config.model}): {text}; run continues"
        self.reminders.append(message)
        print(message, file=self._stream or sys.stderr, flush=True)

    def record(self, usage: dict) -> None:
        c = self.config
        self.calls += 1
        self.spent_usd += self.cost(
            usage.get("prompt_tokens") or 0, billed_output_tokens(usage, c.provider) or 0
        )
        if c.cost_reminder_usd is not None:
            crossed = None
            while self.spent_usd >= self._cost_threshold(self._cost_step):
                crossed = self._cost_threshold(self._cost_step)
                self._cost_step += 1
            if crossed is not None:
                self._remind(
                    f"~{usd(self.spent_usd)} spent, passed {usd(crossed)} "
                    f"(reminder level {usd(c.cost_reminder_usd)}) after {self.calls} calls"
                )
        if c.calls_reminder is not None and self.calls % c.calls_reminder == 0:
            self._remind(f"{self.calls} calls made, ~{usd(self.spent_usd)} spent")


def strict_schema(schema: Any) -> Any:
    """Rewrite a JSON schema into the shape OpenAI's strict mode accepts.

    Strict mode needs every object to list all its properties as required, to forbid
    extra properties and to carry no defaults. Fields with a default become required,
    so the model must fill them in; the values it may choose are unchanged.
    """
    if isinstance(schema, list):
        return [strict_schema(item) for item in schema]
    if not isinstance(schema, dict):
        return schema
    out = {key: strict_schema(value) for key, value in schema.items() if key != "default"}
    for mapping in ("properties", "$defs", "definitions"):
        if isinstance(schema.get(mapping), dict):  # names here are fields, not keywords
            out[mapping] = {name: strict_schema(sub) for name, sub in schema[mapping].items()}
    if isinstance(out.get("properties"), dict):
        out["required"] = list(out["properties"])
        out["additionalProperties"] = False
    return out


def _digest(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


class APIModel:
    def __init__(self, config: APIModelConfig, *, client: httpx.Client | None = None):
        self.config = config
        self.client = client
        self.spend = SpendTracker(config)

    def __repr__(self) -> str:
        return f"APIModel(provider={self.config.provider!r}, model={self.config.model!r})"

    def _api_key(self) -> str:
        key = os.environ.get(self.config.api_key_env, "").strip()
        if not key:
            raise APIRequestError(
                "missing_api_key", f"set the {self.config.api_key_env} environment variable"
            )
        return key

    def payload(self, messages: list[dict[str, str]], schema: dict) -> dict:
        c = self.config
        body: dict[str, Any] = {
            "model": c.model,
            "messages": messages,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": SCHEMA_NAME,
                    "schema": strict_schema(schema) if c.strict_schema else schema,
                    "strict": c.strict_schema,
                },
            },
            "max_completion_tokens": c.max_output_tokens,
            "stream": False,
        }
        if c.temperature is not None:
            body["temperature"] = c.temperature
        if c.seed is not None:
            body["seed"] = c.seed
        if c.reasoning_effort is not None:
            body["reasoning_effort"] = c.reasoning_effort
        return body

    def _send(self, method: str, path: str, key: str, body: dict | None = None):
        """Send with transport-only retries. Returns (response, attempts)."""
        c = self.config
        url = c.base_url.rstrip("/") + path
        headers = {"Authorization": f"Bearer {key}"}
        attempts: list[dict] = []
        for n in range(c.max_transport_retries + 1):
            started = perf_counter()
            record: dict[str, Any] = {"n": n + 1}
            try:
                if self.client is None:
                    with httpx.Client(timeout=c.timeout_seconds) as client:
                        response = client.request(method, url, json=body, headers=headers)
                else:
                    response = self.client.request(
                        method, url, json=body, headers=headers, timeout=c.timeout_seconds
                    )
            except httpx.TransportError as exc:
                record.update(error=type(exc).__name__, seconds=perf_counter() - started)
                attempts.append(record)
                if n == c.max_transport_retries:
                    raise APIRequestError(
                        "transport_error", f"{type(exc).__name__} after {n + 1} attempts"
                    ) from None
                time.sleep(2 ** (n + 1))
                continue
            record.update(
                status_code=response.status_code,
                request_id=response.headers.get("x-request-id"),
                seconds=perf_counter() - started,
            )
            attempts.append(record)
            if response.status_code in RETRYABLE_STATUS and n < c.max_transport_retries:
                retry_after = response.headers.get("retry-after")
                try:
                    wait = min(float(retry_after), 60.0) if retry_after else 2 ** (n + 1)
                except ValueError:
                    wait = 2 ** (n + 1)
                time.sleep(wait)
                continue
            return response, attempts
        raise AssertionError("unreachable")

    def _error_detail(self, response: httpx.Response, key: str) -> str:
        try:
            error = response.json().get("error", {})
            detail = error.get("message", "") if isinstance(error, dict) else str(error)
        except Exception:
            detail = response.text
        return redact(str(detail)[:300], key)

    def list_models(self) -> list[str]:
        key = self._api_key()
        response, _ = self._send("GET", "/models", key)
        if response.status_code != 200:
            raise APIRequestError(f"http_{response.status_code}", self._error_detail(response, key))
        data = response.json().get("data", [])
        return sorted(item.get("id", "") for item in data if isinstance(item, dict))

    def generate(self, messages: list[dict[str, str]], schema: dict) -> Generation:
        key = self._api_key()
        body = self.payload(messages, schema)
        started = perf_counter()
        response, attempts = self._send("POST", "/chat/completions", key, body)
        if response.status_code != 200:
            raise APIRequestError(f"http_{response.status_code}", self._error_detail(response, key))
        try:
            payload = response.json()
        except ValueError:
            raise APIRequestError("invalid_json_response") from None
        payload = payload if isinstance(payload, dict) else {}
        usage = payload.get("usage") if isinstance(payload.get("usage"), dict) else {}
        self.spend.record(usage)
        choices = payload.get("choices")
        choice = choices[0] if isinstance(choices, list) and choices else {}
        message = choice.get("message") if isinstance(choice, dict) else None
        message = message if isinstance(message, dict) else {}
        content = message.get("content")
        finish = choice.get("finish_reason") if isinstance(choice, dict) else None
        status, reason = "complete", None
        if not choice:
            status, reason = "incomplete", "missing_choices"
        elif finish == "length":
            status, reason = "truncated", "output_token_limit"
        elif message.get("refusal"):
            status, reason = "incomplete", "model_refusal"
        elif finish == "content_filter":
            status, reason = "incomplete", "content_filter"
        elif finish not in (None, "stop"):
            status, reason = "incomplete", f"unexpected_finish_{finish}"
        elif not isinstance(content, str) or not content.strip():
            status, reason = "incomplete", "missing_text_content"
        raw = {
            "provider": self.config.provider,
            "requested_model": self.config.model,
            "request_sha256": _digest(body),
            "schema_sha256": _digest(schema),
            "attempts": attempts,
            "estimated_cost_usd": self.spend.cost(
                usage.get("prompt_tokens") or 0,
                billed_output_tokens(usage, self.config.provider) or 0,
            ),
            "final": payload,
        }
        generation = Generation(
            text=content if isinstance(content, str) else "",
            model=str(payload.get("model") or self.config.model),
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=billed_output_tokens(usage, self.config.provider),
            latency_seconds=perf_counter() - started,
            status=status,
            failure_reason=reason,
            raw_response=redact(json.dumps(raw, sort_keys=True), key),
        )
        if status != "complete":
            raise GenerationFailure(generation)
        return generation


def load_model_config(text: str) -> ModelConfig | APIModelConfig:
    raw = json.loads(text)
    if isinstance(raw, dict) and "provider" in raw:
        return APIModelConfig.model_validate(raw)
    return ModelConfig.model_validate(raw)


def model_from_config(config: ModelConfig | APIModelConfig) -> OllamaModel | APIModel:
    if isinstance(config, APIModelConfig):
        return APIModel(config)
    return OllamaModel(config)


def model_from_config_file(path: Path) -> OllamaModel | APIModel:
    """Build a hosted API model (config has ``provider``) or a local Ollama model."""
    return model_from_config(load_model_config(Path(path).read_text(encoding="utf-8")))


GenerationConfig = ModelConfig | APIModelConfig
