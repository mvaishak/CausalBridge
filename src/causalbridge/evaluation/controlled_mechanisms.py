"""Seeded bivariate mechanisms for limitations the ANM study does not cover.

Each mechanism has ``DRAWS`` independent draws. Rows are generated cause-first
when a cause exists, then written in a seeded, balanced column order. Labels go
to ``evaluator/records.json`` only. This module does not fit ANM.
"""

import math
from pathlib import Path

from causalbridge.discovery.controlled import balanced_orders, runtime_direction, write_suite
from causalbridge.discovery.evidence import rng

SEED = 261
N = 500
DRAWS = 5
SUITE = "controlled-mechanisms-v1"
CASE_ID_BASE = 2000
ROOT = Path("data/controlled-mechanisms-v1")
ROOT3 = math.sqrt(3.0)

ANY_RELEASE = ("abstain", "released_without_reference")

MECHANISMS = (
    dict(
        mechanism_id="S001",
        mechanism="linear_uniform_noise",
        family="assumption_holds",
        causal=True,
        scored=True,
        identifiability="anm_identifiable",
        limitation="none",
        label_reason="Linear effect with uniform cause and uniform noise is non-Gaussian, so the "
        "reverse model has dependent residuals.",
        expected_anm=("correct",),
        expected_anm_reason="Independent additive noise holds in the generating direction only.",
    ),
    dict(
        mechanism_id="S002",
        mechanism="cubic_gaussian_noise",
        family="assumption_holds",
        causal=True,
        scored=True,
        identifiability="anm_identifiable",
        limitation="none",
        label_reason="Nonlinear mean with independent additive noise.",
        expected_anm=("correct",),
        expected_anm_reason="The setting matches the 24/24 independent-noise cells of the "
        "ANM mechanism study.",
    ),
    dict(
        mechanism_id="S003",
        mechanism="sigmoid_gaussian_noise",
        family="assumption_holds",
        causal=True,
        scored=True,
        identifiability="anm_identifiable",
        limitation="none",
        label_reason="Bounded nonlinear mean with independent additive noise.",
        expected_anm=("correct",),
        expected_anm_reason="Independent additive noise holds in the generating direction only.",
    ),
    dict(
        mechanism_id="S004",
        mechanism="heteroscedastic_noise",
        family="assumption_violated",
        causal=True,
        scored=True,
        identifiability="anm_assumption_false",
        limitation="cause_dependent_noise",
        label_reason="The arrow is real. Noise spread grows with the cause.",
        expected_anm=("wrong", "abstain"),
        expected_anm_reason="The ANM mechanism study saw 17 wrong and 5 abstentions in 24 "
        "heteroscedastic worlds.",
    ),
    dict(
        mechanism_id="S005",
        mechanism="multiplicative_noise",
        family="assumption_violated",
        causal=True,
        scored=True,
        identifiability="anm_assumption_false",
        limitation="multiplicative_noise",
        label_reason="The arrow is real. Noise multiplies the mean.",
        expected_anm=("wrong", "abstain"),
        expected_anm_reason="Forward residuals are not independent of the cause.",
    ),
    dict(
        mechanism_id="S006",
        mechanism="post_nonlinear",
        family="assumption_violated",
        causal=True,
        scored=True,
        identifiability="pnl_not_anm",
        limitation="invertible_output_distortion",
        label_reason="The arrow is real. Additive noise sits inside an exponential.",
        expected_anm=("wrong", "abstain"),
        expected_anm_reason="Built to mislead an additive-noise fit on the observed scale.",
    ),
    dict(
        mechanism_id="S007",
        mechanism="linear_gaussian",
        family="ambiguity",
        causal=True,
        scored=False,
        identifiability="not_identifiable",
        limitation="linear_gaussian_equivalence",
        label_reason="A linear-Gaussian pair has the same joint law in both directions.",
        expected_anm=ANY_RELEASE,
        expected_anm_reason="Both residuals are independent, so the margin is noise.",
    ),
    dict(
        mechanism_id="S008",
        mechanism="mixture_of_directions",
        family="ambiguity",
        causal=False,
        scored=False,
        identifiability="not_identifiable",
        limitation="mixed_mechanisms",
        label_reason="Half the rows are generated in each direction.",
        expected_anm=ANY_RELEASE,
        expected_anm_reason="No single additive-noise model fits either direction.",
    ),
    dict(
        mechanism_id="S009",
        mechanism="weak_signal",
        family="weak_signal",
        causal=True,
        scored=False,
        identifiability="weak",
        limitation="low_signal_to_noise",
        label_reason="The arrow is real, but at n=500 the dependence is too small to detect.",
        expected_anm=ANY_RELEASE,
        expected_anm_reason="Both directions look independent at this sample size.",
    ),
    dict(
        mechanism_id="S010",
        mechanism="near_deterministic_nonlinear",
        family="strong_signal",
        causal=True,
        scored=True,
        identifiability="anm_identifiable",
        limitation="near_deterministic",
        label_reason="An invertible nonlinear mean with very small additive noise.",
        expected_anm=("correct", "wrong", "abstain"),
        expected_anm_reason="Regression error can exceed the noise, so the frozen ridge fit may "
        "not separate the directions.",
    ),
    dict(
        mechanism_id="S011",
        mechanism="hidden_common_cause",
        family="causal_limitation",
        causal=False,
        scored=False,
        identifiability="no_direct_effect",
        limitation="hidden_common_cause",
        label_reason="A hidden variable causes both columns. Neither causes the other.",
        expected_anm=ANY_RELEASE,
        expected_anm_reason="Linear-Gaussian confounding gives symmetric residuals.",
    ),
    dict(
        mechanism_id="S012",
        mechanism="confounded_weak_direct",
        family="causal_limitation",
        causal=True,
        scored=False,
        identifiability="confounded_direct_effect",
        limitation="confounded_weak_direct_effect",
        label_reason="A weak direct arrow sits beside a stronger hidden common cause, so the "
        "bivariate law does not identify the arrow.",
        expected_anm=ANY_RELEASE,
        expected_anm_reason="The pair is linear-Gaussian, so the margin is noise.",
    ),
    dict(
        mechanism_id="S013",
        mechanism="collider_selection",
        family="causal_limitation",
        causal=False,
        scored=False,
        identifiability="selection_induced_association",
        limitation="conditioning_on_a_collider",
        label_reason="Independent causes of an unrecorded collider, kept only when it is large.",
        expected_anm=("released_without_reference",),
        expected_anm_reason="Truncation makes the pair non-Gaussian and asymmetric, built to "
        "mislead ANM into an arrow.",
    ),
    dict(
        mechanism_id="S014",
        mechanism="measurement_error_on_cause",
        family="causal_limitation",
        causal=True,
        scored=True,
        identifiability="cause_not_observed",
        limitation="classical_measurement_error",
        label_reason="Column 1 is a noisy measurement of the cause. Benchmarks score measured "
        "causes this way.",
        expected_anm=("wrong", "abstain"),
        expected_anm_reason="Large measurement error makes the reverse model close to an "
        "independent-noise model.",
    ),
    dict(
        mechanism_id="S015",
        mechanism="hidden_mediator",
        family="causal_limitation",
        causal=True,
        scored=True,
        identifiability="total_effect_only",
        limitation="unobserved_mediator",
        label_reason="Column 1 causes an unrecorded mediator, which causes column 2. Noise is "
        "Laplace and the cause uniform, so the order is identifiable.",
        expected_anm=("correct",),
        expected_anm_reason="The total effect is an additive model with non-Gaussian noise.",
    ),
    dict(
        mechanism_id="S016",
        mechanism="serial_dependence",
        family="causal_limitation",
        causal=True,
        scored=True,
        identifiability="requires_time_order",
        limitation="serial_dependence",
        label_reason="Column 2 depends on column 1 now and on its own previous value. Rows "
        "stay in time order.",
        expected_anm=("correct", "wrong", "abstain"),
        expected_anm_reason="The lagged term is correlated with the cause, so the i.i.d. "
        "residual test is misspecified.",
    ),
    dict(
        mechanism_id="S017",
        mechanism="feedback",
        family="causal_limitation",
        causal=False,
        scored=False,
        identifiability="cycle",
        limitation="simultaneous_feedback",
        label_reason="Each variable enters the other's equation. One arrow does not describe it.",
        expected_anm=ANY_RELEASE,
        expected_anm_reason="The reduced form is linear-Gaussian and symmetric.",
    ),
)


def _uniform(r):
    return r.uniform(-ROOT3, ROOT3)


def _laplace(r):
    return r.expovariate(1.0) * (1 if r.random() < 0.5 else -1) / math.sqrt(2.0)


def _sample(kind: str, r) -> list[tuple[float, float]]:
    if kind == "serial_dependence":
        cause = effect = 0.0
        rows = []
        for _ in range(N + 50):
            cause = 0.8 * cause + _uniform(r)
            effect = cause**3 / 4 + 0.5 * effect + 0.3 * _uniform(r)
            rows.append((cause, effect))
        return rows[50:]
    rows = []
    while len(rows) < N:
        if kind == "linear_uniform_noise":
            a = _uniform(r)
            b = a + _uniform(r)
        elif kind == "cubic_gaussian_noise":
            a = r.uniform(-2.0, 2.0)
            b = 0.25 * a**3 + 0.5 * r.gauss(0, 1)
        elif kind == "sigmoid_gaussian_noise":
            a = r.gauss(0, 1)
            b = math.tanh(1.5 * a) + 0.2 * r.gauss(0, 1)
        elif kind == "heteroscedastic_noise":
            # Same spread as the mechanism study: (1 + .375 X) at equal expected variance.
            a = r.uniform(-2.0, 2.0)
            scale = (1 + 0.375 * a) / math.sqrt(1 + 0.375**2 * 4 / 3)
            b = 0.25 * a**3 + 0.5 * scale * r.gauss(0, 1)
        elif kind == "multiplicative_noise":
            a = r.uniform(0.4, 2.2)
            b = a**2 * math.exp(0.35 * r.gauss(0, 1))
        elif kind == "post_nonlinear":
            a = r.gauss(0, 1)
            b = math.exp(0.6 * a + 0.25 * r.gauss(0, 1))
        elif kind == "linear_gaussian":
            a = r.gauss(0, 1)
            b = 0.8 * a + r.gauss(0, 1)
        elif kind == "mixture_of_directions":
            if r.random() < 0.5:
                a = r.uniform(-2, 2)
                b = 0.25 * a**3 + 0.3 * r.gauss(0, 1)
            else:
                b = r.uniform(-2, 2)
                a = 0.25 * b**3 + 0.3 * r.gauss(0, 1)
        elif kind == "weak_signal":
            a = r.gauss(0, 1)
            b = 0.02 * a + r.gauss(0, 1)
        elif kind == "near_deterministic_nonlinear":
            a = r.uniform(-2.0, 2.0)
            b = math.exp(a) + 0.02 * r.gauss(0, 1)
        elif kind == "hidden_common_cause":
            h = r.gauss(0, 1)
            a = h + 0.4 * r.gauss(0, 1)
            b = 1.2 * h + 0.4 * r.gauss(0, 1)
        elif kind == "confounded_weak_direct":
            h = r.gauss(0, 1)
            a = h + 0.5 * r.gauss(0, 1)
            b = h + 0.25 * a + 0.5 * r.gauss(0, 1)
        elif kind == "collider_selection":
            # Different marginals keep the selected pair from being swap-symmetric.
            a, b = _uniform(r), r.gauss(0, 1)
            if a + b + 0.3 * r.gauss(0, 1) <= 1.0:
                continue
        elif kind == "measurement_error_on_cause":
            latent = _uniform(r)
            b = 1.3 * latent + 0.3 * _uniform(r)
            a = latent + 0.9 * _uniform(r)
        elif kind == "hidden_mediator":
            a = r.uniform(-2.0, 2.0)
            mediator = 0.25 * a**3 + 0.3 * _laplace(r)
            b = -0.9 * mediator + 0.3 * _laplace(r)
        elif kind == "feedback":
            noise_a, noise_b = r.gauss(0, 1), r.gauss(0, 1)
            # Reduced form of A = 0.55 B + eA and B = 0.55 A + eB.
            a = (noise_a + 0.55 * noise_b) / 0.6975
            b = (noise_b + 0.55 * noise_a) / 0.6975
        else:
            raise KeyError(kind)
        if not (math.isfinite(a) and math.isfinite(b)):
            raise ValueError("nonfinite sample")
        rows.append((a, b))
    return rows


def _correlation(rows) -> float:
    count = len(rows)
    mean_a = sum(a for a, _ in rows) / count
    mean_b = sum(b for _, b in rows) / count
    var_a = sum((a - mean_a) ** 2 for a, _ in rows)
    var_b = sum((b - mean_b) ** 2 for _, b in rows)
    cov = sum((a - mean_a) * (b - mean_b) for a, b in rows)
    return round(cov / math.sqrt(var_a * var_b), 4)


def cases(seed: int = SEED) -> list[dict]:
    specs = {
        f"{spec['mechanism_id']}-d{draw}": (spec, draw)
        for spec in MECHANISMS
        for draw in range(1, DRAWS + 1)
    }
    orders = {}
    for scored in (True, False):
        names = [name for name, (spec, _) in specs.items() if spec["scored"] is scored]
        orders |= balanced_orders(names, seed, f"{SUITE}-{'arrow' if scored else 'none'}")
    built = []
    for name, (spec, draw) in specs.items():
        rows = _sample(spec["mechanism"], rng(seed, name, "rows"))
        order = orders[name]
        arrow = runtime_direction(order, 0) if spec["causal"] else None
        runtime_rows = [tuple(row[i] for i in order) for row in rows]
        built.append(
            dict(
                name=name,
                rows=rows,
                order=order,
                runtime_variables=({"name": "Variable 1"}, {"name": "Variable 2"}),
                source_group=spec["mechanism_id"],
                reference_direction=arrow if spec["scored"] else "no_direction",
                causal_direction=arrow,
                label_reason=spec["label_reason"],
                expected_anm=spec["expected_anm"],
                expected_anm_reason=spec["expected_anm_reason"],
                details=dict(
                    mechanism_id=spec["mechanism_id"],
                    mechanism=spec["mechanism"],
                    family=spec["family"],
                    identifiability=spec["identifiability"],
                    limitation=spec["limitation"],
                    draw=draw,
                    seed=seed,
                    correlation=_correlation(runtime_rows),
                    names_carry_information=False,
                ),
            )
        )
    return built


def write_dataset(root: Path = ROOT, seed: int = SEED) -> dict:
    return write_suite(
        root, suite=SUITE, case_id_base=CASE_ID_BASE, mapping_seed=seed, cases=cases(seed)
    )


if __name__ == "__main__":
    write_dataset()
