"""Seeded bivariate mechanisms for limitations the ANM study does not cover.

Rows contain no direction label. ``records`` keeps the generating story.
Seed 261 and case order are part of the sample. This module does not fit ANM.
"""

import json
import math
import random
from pathlib import Path

SEED = 261
N = 500
VERSION = "controlled-mechanisms-v1"

CASES = (
    {
        "case_id": "S001",
        "mechanism": "linear_anm_holds",
        "family": "assumption_holds",
        "reference_direction": "first_to_second",
        "identifiability": "anm_identifiable",
        "limitation": "none",
        "note": (
            "Linear mean with small independent additive noise. "
            "A linear-Gaussian reader still cannot separate the directions."
        ),
    },
    {
        "case_id": "S002",
        "mechanism": "nonlinear_anm_holds",
        "family": "assumption_holds",
        "reference_direction": "first_to_second",
        "identifiability": "anm_identifiable",
        "limitation": "none",
        "note": "Cubic cause with independent additive noise.",
    },
    {
        "case_id": "S003",
        "mechanism": "sigmoid_anm_holds",
        "family": "assumption_holds",
        "reference_direction": "first_to_second",
        "identifiability": "anm_identifiable",
        "limitation": "none",
        "note": "Bounded nonlinear mean with independent additive noise.",
    },
    {
        "case_id": "S004",
        "mechanism": "heteroscedastic_violation",
        "family": "assumption_violated",
        "reference_direction": "first_to_second",
        "identifiability": "anm_assumption_false",
        "limitation": "cause_dependent_noise",
        "note": "Same cubic mean as S002, but the noise spread grows with the cause.",
    },
    {
        "case_id": "S005",
        "mechanism": "multiplicative_violation",
        "family": "assumption_violated",
        "reference_direction": "first_to_second",
        "identifiability": "anm_assumption_false",
        "limitation": "multiplicative_noise",
        "note": "The noise multiplies the mean, so the pair is not an additive-noise model.",
    },
    {
        "case_id": "S006",
        "mechanism": "post_nonlinear",
        "family": "assumption_violated",
        "reference_direction": "first_to_second",
        "identifiability": "pnl_not_anm",
        "limitation": "invertible_output_distortion",
        "note": "Noise is additive before an exponential output map.",
    },
    {
        "case_id": "S007",
        "mechanism": "linear_gaussian_ambiguous",
        "family": "ambiguity",
        "reference_direction": None,
        "identifiability": "not_identifiable",
        "limitation": "linear_gaussian_equivalence",
        "note": (
            "Generated first-to-second, but the observational law is also "
            "linear-Gaussian in reverse. No reference arrow is scored."
        ),
    },
    {
        "case_id": "S008",
        "mechanism": "mixture_of_directions",
        "family": "ambiguity",
        "reference_direction": None,
        "identifiability": "not_identifiable",
        "limitation": "mixed_mechanisms",
        "note": "Half the rows are generated in each direction.",
    },
    {
        "case_id": "S009",
        "mechanism": "weak_signal",
        "family": "weak_signal",
        "reference_direction": "first_to_second",
        "identifiability": "weak",
        "limitation": "low_signal_to_noise",
        "note": "The cause shifts the effect by a small fraction of the noise.",
    },
    {
        "case_id": "S010",
        "mechanism": "strong_low_noise",
        "family": "strong_signal",
        "reference_direction": "first_to_second",
        "identifiability": "anm_identifiable",
        "limitation": "near_deterministic",
        "note": "A strong linear effect with very small noise.",
    },
    {
        "case_id": "S011",
        "mechanism": "confounder_no_direct",
        "family": "causal_limitation",
        "reference_direction": None,
        "identifiability": "no_direct_effect",
        "limitation": "hidden_common_cause",
        "note": "A hidden variable causes both measurements. Neither causes the other.",
    },
    {
        "case_id": "S012",
        "mechanism": "confounder_plus_weak_direct",
        "family": "causal_limitation",
        "reference_direction": "first_to_second",
        "identifiability": "confounded_direct_effect",
        "limitation": "confounded_weak_direct_effect",
        "note": "A real direct arrow sits beside a stronger hidden common cause.",
    },
    {
        "case_id": "S013",
        "mechanism": "collider_selection",
        "family": "causal_limitation",
        "reference_direction": None,
        "identifiability": "selection_induced_association",
        "limitation": "conditioning_on_a_collider",
        "note": "Independent causes of an unrecorded collider, kept only when it is large.",
    },
    {
        "case_id": "S014",
        "mechanism": "measurement_error_on_cause",
        "family": "causal_limitation",
        "reference_direction": "first_to_second",
        "identifiability": "cause_not_observed",
        "limitation": "classical_measurement_error",
        "note": "Column 1 is a noisy copy of the latent cause, not the cause itself.",
    },
    {
        "case_id": "S015",
        "mechanism": "hidden_mediator",
        "family": "causal_limitation",
        "reference_direction": "first_to_second",
        "identifiability": "total_effect_only",
        "limitation": "unobserved_mediator",
        "note": "Column 1 causes an unrecorded mediator, which causes column 2.",
    },
    {
        "case_id": "S016",
        "mechanism": "time_dependent",
        "family": "causal_limitation",
        "reference_direction": "first_to_second",
        "identifiability": "requires_time_order",
        "limitation": "serial_dependence",
        "note": "Column 2 depends on column 1 and on its own previous value.",
    },
    {
        "case_id": "S017",
        "mechanism": "feedback",
        "family": "causal_limitation",
        "reference_direction": None,
        "identifiability": "cycle",
        "limitation": "simultaneous_feedback",
        "note": "Each variable enters the structural equation of the other.",
    },
)


def _gauss(rng: random.Random) -> float:
    return rng.gauss(0.0, 1.0)


def _pair(left: float, right: float) -> tuple[float, float]:
    if not (math.isfinite(left) and math.isfinite(right)):
        raise ValueError("nonfinite sample")
    return (left, right)


def _sample(kind: str, rng: random.Random) -> list[tuple[float, float]]:
    rows: list[tuple[float, float]] = []
    for _ in range(N):
        if kind == "linear_anm_holds":
            cause = _gauss(rng)
            effect = 1.4 * cause + 0.35 * _gauss(rng)
        elif kind == "nonlinear_anm_holds":
            cause = rng.uniform(-2.0, 2.0)
            effect = cause**3 + 0.35 * _gauss(rng)
        elif kind == "sigmoid_anm_holds":
            cause = _gauss(rng)
            effect = math.tanh(1.5 * cause) + 0.2 * _gauss(rng)
        elif kind == "heteroscedastic_violation":
            cause = rng.uniform(-2.0, 2.0)
            effect = cause**3 + abs(cause) * 0.8 * _gauss(rng)
        elif kind == "multiplicative_violation":
            cause = rng.uniform(0.4, 2.2)
            effect = (cause**2) * math.exp(0.35 * _gauss(rng))
        elif kind == "linear_gaussian_ambiguous":
            cause = _gauss(rng)
            effect = 0.8 * cause + _gauss(rng)
        elif kind == "weak_signal":
            cause = _gauss(rng)
            effect = 0.12 * cause + _gauss(rng)
        elif kind == "strong_low_noise":
            cause = _gauss(rng)
            effect = 2.5 * cause + 0.05 * _gauss(rng)
        elif kind == "confounder_no_direct":
            common = _gauss(rng)
            cause = common + 0.4 * _gauss(rng)
            effect = 1.2 * common + 0.4 * _gauss(rng)
        elif kind == "confounder_plus_weak_direct":
            common = _gauss(rng)
            cause = common + 0.5 * _gauss(rng)
            effect = common + 0.25 * cause + 0.5 * _gauss(rng)
        elif kind == "collider_selection":
            while True:
                cause = _gauss(rng)
                effect = _gauss(rng)
                collider = cause + effect + 0.3 * _gauss(rng)
                if collider > 1.2:
                    break
        elif kind == "measurement_error_on_cause":
            latent = _gauss(rng)
            effect = 1.3 * latent + 0.3 * _gauss(rng)
            cause = latent + 0.9 * _gauss(rng)
        elif kind == "post_nonlinear":
            cause = _gauss(rng)
            effect = math.exp(0.6 * cause + 0.25 * _gauss(rng))
        elif kind == "hidden_mediator":
            cause = _gauss(rng)
            mediator = 1.1 * cause + 0.3 * _gauss(rng)
            effect = -0.9 * mediator + 0.3 * _gauss(rng)
        elif kind == "time_dependent":
            break
        elif kind == "mixture_of_directions":
            if rng.random() < 0.5:
                cause = rng.uniform(-2, 2)
                effect = cause**3 + 0.3 * _gauss(rng)
            else:
                effect = rng.uniform(-2, 2)
                cause = effect**3 + 0.3 * _gauss(rng)
        elif kind == "feedback":
            noise_a, noise_b = _gauss(rng), _gauss(rng)
            # Reduced form of A = 0.55 B + eA and B = 0.55 A + eB.
            cause = (noise_a + 0.55 * noise_b) / 0.6975
            effect = (noise_b + 0.55 * noise_a) / 0.6975
        else:
            raise KeyError(kind)
        if kind != "time_dependent":
            rows.append(_pair(cause, effect))
    if kind == "time_dependent":
        cause = 0.0
        effect = 0.0
        for _ in range(N + 20):
            cause = 0.85 * cause + _gauss(rng)
            effect = 0.75 * cause + 0.45 * effect + 0.35 * _gauss(rng)
            rows.append(_pair(cause, effect))
        rows = rows[20:]
    return rows


def _correlation(rows: list[tuple[float, float]]) -> float:
    count = len(rows)
    mean_left = sum(left for left, _ in rows) / count
    mean_right = sum(right for _, right in rows) / count
    variance_left = sum((left - mean_left) ** 2 for left, _ in rows)
    variance_right = sum((right - mean_right) ** 2 for _, right in rows)
    covariance = sum((left - mean_left) * (right - mean_right) for left, right in rows)
    if variance_left <= 0 or variance_right <= 0:
        raise ValueError("constant sample")
    return round(covariance / math.sqrt(variance_left * variance_right), 4)


def render_rows(rows: list[tuple[float, float]]) -> str:
    return "".join(f"{left:.8g} {right:.8g}\n" for left, right in rows)


def generate(seed: int = SEED) -> tuple[dict, dict[str, str]]:
    """Return the evaluator payload and one unlabeled text body per case."""
    rng = random.Random(seed)
    records = []
    bodies = {}
    for spec in CASES:
        rows = _sample(spec["mechanism"], rng)
        record = dict(spec)
        record.update(seed=seed, rows=len(rows), correlation=_correlation(rows))
        records.append(record)
        bodies[spec["case_id"]] = render_rows(rows)
    payload = {
        "version": VERSION,
        "seed": seed,
        "excluded_external_benchmarks": [
            "Tuebingen CauseEffectPairs",
            "Sachs protein signaling",
        ],
        "cases": records,
    }
    return payload, bodies


def write_dataset(root: Path, seed: int = SEED) -> dict:
    payload, bodies = generate(seed)
    runtime = root / "runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    for case_id, body in bodies.items():
        (runtime / f"{case_id}.txt").write_text(body)
    (root / "records.json").write_text(json.dumps(payload, indent=2) + "\n")
    return payload
