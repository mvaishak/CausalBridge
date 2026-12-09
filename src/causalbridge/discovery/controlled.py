"""Controlled pair suites in the same handoff shape as the Tübingen pilot.

A suite directory has ``runtime/`` (rows, variable text, hashes) and
``evaluator/records.json`` (labels). ``load_runtime`` never opens the evaluator
directory, so the same rows can be run before any label is read.
"""

import hashlib
import json
import math
import random
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from causalbridge.discovery.anm_requests import read_json
from causalbridge.discovery.contracts import Digest, RuntimePair, Variable
from causalbridge.discovery.evidence import digest, rng
from causalbridge.discovery.loader import PreparedPilot
from causalbridge.schemas import Record

RUNTIME_VERSION = "controlled-suite-runtime-v1"
EVALUATOR_VERSION = "controlled-suite-evaluator-v1"
Arrow = Literal["first_to_second", "second_to_first"]
Reference = Literal["first_to_second", "second_to_first", "no_direction"]
ANMOutcome = Literal["correct", "wrong", "abstain", "released_without_reference", "error"]
Order = tuple[Literal[0, 1], Literal[0, 1]]


class SuiteCase(Record):
    name: str = Field(pattern=r"^[A-Za-z0-9_.-]+$")
    file: str = Field(pattern=r"^[A-Za-z0-9_.-]+\.txt$")
    sha256: Digest
    row_count: int = Field(strict=True, ge=8)
    variables: tuple[Variable, Variable]


class RuntimeManifest(Record):
    version: Literal["controlled-suite-runtime-v1"]
    suite: str = Field(min_length=1)
    case_id_base: int = Field(strict=True, ge=2000)
    mapping_seed: int = Field(strict=True, ge=0)
    minimum_rows: int = Field(default=100, strict=True, ge=8)
    cases: tuple[SuiteCase, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def unique(self):
        if len({c.name for c in self.cases}) != len(self.cases):
            raise ValueError("Suite case names must be unique")
        if len({c.file for c in self.cases}) != len(self.cases):
            raise ValueError("Suite case files must be unique")
        return self


class EvaluatorCase(Record):
    """Labels in runtime-column terms. ``causal_direction`` is the generating arrow."""

    name: str
    source_group: str = Field(min_length=1)
    reference_direction: Reference
    causal_direction: Arrow | None
    original_to_runtime_column_order: Order
    label_reason: str = Field(min_length=1)
    expected_anm: tuple[ANMOutcome, ...] = Field(min_length=1)
    expected_anm_reason: str = Field(min_length=1)
    data_sha256: Digest
    row_count: int = Field(strict=True, ge=8)
    details: dict[str, str | int | float | bool | None] = {}

    @model_validator(mode="after")
    def consistent(self):
        if sorted(self.original_to_runtime_column_order) != [0, 1]:
            raise ValueError("Column order must be a permutation of (0, 1)")
        if (
            self.reference_direction != "no_direction"
            and self.causal_direction != self.reference_direction
        ):
            raise ValueError("A scored arrow must be the generating arrow")
        scored = self.reference_direction != "no_direction"
        allowed = (
            {"correct", "wrong", "abstain", "error"}
            if scored
            else {"abstain", "released_without_reference", "error"}
        )
        if not set(self.expected_anm) <= allowed:
            raise ValueError("Expected ANM outcomes do not fit the reference label")
        return self


class EvaluatorFile(Record):
    version: Literal["controlled-suite-evaluator-v1"]
    suite: str
    cases: tuple[EvaluatorCase, ...]


def balanced_orders(names, seed: int, purpose: str) -> dict[str, Order]:
    """Seeded shuffle; half the names keep generation order, half are swapped."""
    names = sorted(names)
    rng(seed, purpose, "column-order").shuffle(names)
    swapped = set(names[: (len(names) + 1) // 2])
    return {name: ((1, 0) if name in swapped else (0, 1)) for name in names}


def runtime_direction(order: Order, cause_column: int) -> Arrow:
    """Name the arrow after columns are rearranged as ``runtime[j] = original[order[j]]``."""
    return "first_to_second" if order.index(cause_column) == 0 else "second_to_first"


def _format(value: float, precision: str) -> str:
    return repr(value) if precision == "repr" else format(value, precision)


def write_suite(
    root: Path,
    *,
    suite: str,
    case_id_base: int,
    mapping_seed: int,
    cases: list[dict],
    precision: str = ".8g",
) -> dict:
    """Write runtime rows in runtime column order and a separate evaluator file.

    Each case supplies ``rows`` and ``variables`` in generation order plus
    ``order`` and the evaluator fields. Positional names such as "Variable 1"
    go in ``runtime_variables`` so they are not permuted with the columns.
    Existing runtime text files are replaced.
    """
    root = Path(root)
    runtime, evaluator = root / "runtime", root / "evaluator"
    runtime.mkdir(parents=True, exist_ok=True)
    evaluator.mkdir(parents=True, exist_ok=True)
    for stale in runtime.glob("*.txt"):
        stale.unlink()
    manifest_cases, records = [], []
    for case in cases:
        order = case["order"]
        rows = [tuple(row[i] for i in order) for row in case["rows"]]
        body = "".join(" ".join(_format(v, precision) for v in row) + "\n" for row in rows)
        file = case["name"] + ".txt"
        (runtime / file).write_text(body)
        sha = hashlib.sha256(body.encode()).hexdigest()
        variables = case.get("runtime_variables") or [case["variables"][i] for i in order]
        manifest_cases.append(
            dict(name=case["name"], file=file, sha256=sha, row_count=len(rows), variables=variables)
        )
        record = {k: case[k] for k in EvaluatorCase.model_fields if k in case}
        record.update(
            name=case["name"],
            original_to_runtime_column_order=list(order),
            data_sha256=sha,
            row_count=len(rows),
        )
        records.append(EvaluatorCase.model_validate(record).model_dump(mode="json"))
    manifest = RuntimeManifest(
        version=RUNTIME_VERSION,
        suite=suite,
        case_id_base=case_id_base,
        mapping_seed=mapping_seed,
        cases=tuple(SuiteCase.model_validate(c) for c in manifest_cases),
    ).model_dump(mode="json")
    payload = EvaluatorFile(
        version=EVALUATOR_VERSION, suite=suite, cases=tuple(records)
    ).model_dump(mode="json")
    (runtime / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (evaluator / "records.json").write_text(json.dumps(payload, indent=2) + "\n")
    return payload


def _rows(path: Path) -> list[tuple[float, float]]:
    rows = []
    for line in path.read_text().splitlines():
        values = line.split()
        if len(values) != 2:
            raise ValueError("Suite rows must have exactly two columns")
        row = tuple(map(float, values))
        if not all(math.isfinite(v) for v in row):
            raise ValueError("Suite rows must be finite")
        rows.append(row)
    return rows


def case_ids(manifest: RuntimeManifest) -> dict[str, str]:
    """Opaque IDs shuffled from case names only, as the Tübingen loader does."""
    names = sorted(c.name for c in manifest.cases)
    ids = list(range(manifest.case_id_base, manifest.case_id_base + len(names)))
    random.Random(manifest.mapping_seed).shuffle(ids)
    return {name: f"D{opaque:04d}" for name, opaque in zip(names, ids, strict=True)}


def load_runtime(root: Path) -> tuple[RuntimeManifest, tuple[RuntimePair, ...], dict[str, str]]:
    """Verify hashes and build runtime pairs from ``runtime/`` alone."""
    runtime = Path(root) / "runtime"
    manifest = RuntimeManifest.model_validate(read_json(runtime / "manifest.json"))
    ids = case_ids(manifest)
    pairs = []
    for case in manifest.cases:
        path = runtime / case.file
        if hashlib.sha256(path.read_bytes()).hexdigest() != case.sha256:
            raise ValueError("Suite file hash mismatch: " + case.file)
        rows = _rows(path)
        if len(rows) != case.row_count or len(rows) < manifest.minimum_rows:
            raise ValueError("Suite case has the wrong or too few rows: " + case.name)
        if any(len(set(column)) < 3 for column in zip(*rows, strict=True)):
            raise ValueError("Suite case has insufficient variation: " + case.name)
        pairs.append(RuntimePair(case_id=ids[case.name], variables=case.variables, rows=rows))
    return manifest, tuple(pairs), ids


def load_evaluator(root: Path, manifest: RuntimeManifest, pairs, ids) -> tuple[dict, ...]:
    """Read labels after a run and join them to runtime pairs by case name and hash."""
    payload = EvaluatorFile.model_validate(read_json(Path(root) / "evaluator" / "records.json"))
    if payload.suite != manifest.suite:
        raise ValueError("Evaluator belongs to another suite")
    labels = {c.name: c for c in payload.cases}
    if len(labels) != len(payload.cases) or set(labels) != set(ids):
        raise ValueError("Evaluator must label every runtime case exactly once")
    by_id = {pair.case_id: pair for pair in pairs}
    rows = []
    for case in manifest.cases:
        label, pair = labels[case.name], by_id[ids[case.name]]
        if label.data_sha256 != case.sha256 or label.row_count != case.row_count:
            raise ValueError("Evaluator label does not match runtime file: " + case.name)
        rows.append(
            dict(
                case_id=pair.case_id,
                suite=manifest.suite,
                suite_case=case.name,
                source_group=label.source_group,
                split="controlled",
                weight=1.0,
                reference_direction=label.reference_direction,
                causal_direction=label.causal_direction,
                original_to_runtime_column_order=list(label.original_to_runtime_column_order),
                expected_anm=list(label.expected_anm),
                expected_anm_reason=label.expected_anm_reason,
                label_reason=label.label_reason,
                source_digest=digest(pair.model_dump()),
                data_sha256=case.sha256,
                row_count=case.row_count,
                details=dict(label.details),
            )
        )
    return tuple(rows)


def prepare_controlled(root: Path) -> PreparedPilot:
    manifest, pairs, ids = load_runtime(root)
    evaluator = load_evaluator(root, manifest, pairs, ids)
    labels = [e["reference_direction"] for e in evaluator]
    return PreparedPilot(
        pairs,
        evaluator,
        dict(
            version=manifest.version,
            suite=manifest.suite,
            manifest_digest=digest(manifest.model_dump(mode="json")),
            included_count=len(pairs),
            arrow_count=sum(label != "no_direction" for label in labels),
            no_direction_count=labels.count("no_direction"),
            warning="Controlled suite; abstention is the correct answer for no_direction.",
        ),
    )
