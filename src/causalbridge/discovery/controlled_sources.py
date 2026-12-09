"""Sachs CD3/CD28 and Causal Chambers pairs in the controlled-suite format.

Both builders read a committed source file, check its SHA-256, and write
runtime rows in a seeded, balanced column order. Labels are written only to
``evaluator/records.json``. Row order is kept as published.
"""

import csv
import hashlib
from pathlib import Path

from causalbridge.discovery.controlled import balanced_orders, runtime_direction, write_suite

MAPPING_SEED = 261

SACHS_ROOT = Path("data/sachs-cd3cd28-v1")
SACHS_SUITE = "sachs-cd3cd28-v1"
SACHS_SOURCE = dict(
    url="https://zenodo.org/records/7681811/files/sachs.zip?download=1",
    doi="10.5281/zenodo.7681811",
    license="CC BY 4.0",
    zip_md5="d50ccd7f88bb3705bcf6eda3978bcc41",
    zip_sha256="42d3c5eef7804ce065dec7e16edebb606e0e5b4ae6298310e55e1ca053b959b2",
    data_member="Data Files/cd3cd28.csv",
    data_sha256="07087f7020995980f998b6683a85bb974b6e129cd4ce3a8cd55633ab79b814d0",
    truth_member="GroundTruth.csv",
    truth_sha256="67b05a985ce34957a9e7b482487600252585196059d446212819e28f2cc3f9cb",
)
SACHS_UNIT = "single-cell flow cytometry intensity (arbitrary units)"
SACHS_VARIABLES = {
    "Raf": "Raf phosphorylated at S259",
    "Mek": "Mek1/2 phosphorylated at S217/S221",
    "Plcg": "PLC-gamma phosphorylated at Y783",
    "PIP2": "PIP2 (phosphatidylinositol 4,5-bisphosphate)",
    "PIP3": "PIP3 (phosphatidylinositol 3,4,5-trisphosphate)",
    "Erk": "Erk1/2 (p44/42 MAPK) phosphorylated at T202/Y204",
    "Akt": "Akt phosphorylated at S473",
    "PKA": "PKA substrates phosphorylated at an R-x-x-S/T motif",
    "PKC": "PKC phosphorylated at the site homologous to S660 of PKC-betaII",
    "P38": "p38 MAPK phosphorylated at T180/Y182",
    "Jnk": "JNK phosphorylated at T183/Y185",
}
DIRECT = {("PKA", "Raf"), ("Raf", "Mek"), ("Mek", "Erk"), ("Plcg", "PIP2"), ("PIP3", "PIP2")}
SACHS_INCLUDED = (
    ("PKA", "Jnk"),
    ("PKC", "Jnk"),
    ("PKA", "P38"),
    ("PKC", "P38"),
    ("PKA", "Akt"),
    ("PKA", "Erk"),
    ("Mek", "Erk"),
    ("PKA", "Mek"),
    ("PKC", "Mek"),
    ("Raf", "Mek"),
    ("PKA", "Raf"),
    ("PKC", "Raf"),
    ("Plcg", "PIP2"),
    ("PIP3", "PIP2"),
)
SACHS_EXCLUDED = (
    ("PIP3", "Akt", "Consensus arc that Sachs et al. (2005) did not recover."),
    ("PIP2", "PKC", "Consensus arc that Sachs et al. (2005) did not recover."),
    ("Plcg", "PKC", "Consensus arc that Sachs et al. (2005) did not recover."),
    ("PIP3", "Plcg", "Direction disputed: Sachs et al. (2005) inferred Plcg to PIP3."),
    ("PIP3", "PKA", "Two-way pair: the consensus file lists both directions."),
    ("PKA", "PIP3", "Two-way pair: the consensus file lists both directions."),
    ("PKC", "PKA", "Reported by Sachs et al. (2005) but not in the consensus graph."),
    (
        "Erk",
        "Akt",
        "Reported by Sachs et al. (2005) and supported by its siRNA check, "
        "but not in the consensus graph.",
    ),
)

CHAMBERS_ROOT = Path("data/causal-chambers-lt-v1")
CHAMBERS_SUITE = "causal-chambers-lt-v1"
CHAMBERS_ROWS = 1000
CHAMBERS_SOURCE = dict(
    url="https://causalchamber.s3.eu-central-1.amazonaws.com/downloadables/"
    "lt_interventions_standard_v1.zip",
    dataset="lt_interventions_standard_v1",
    experiment="uniform_reference",
    license="CC BY 4.0",
    zip_md5="476664d024f88e8b7640998bb5e9ee33",
    zip_sha256="8781960b5fff5d752f57566393d4b0f8706cac9b2cd2a3d3226442f17c7bab60",
    data_member="lt_interventions_standard_v1/uniform_reference.csv",
    data_sha256="dabfabf99e7919941a761335c813063b243f35e0302eb53cfdf69d7c9368719f",
    truth_url="https://raw.githubusercontent.com/juangamella/causal-chamber-package/main/"
    "causalchamber/ground_truth/adjacencies/adjacency_lt_standard.csv",
    truth_sha256="753c1376140cbab550b395c05b84dca152e7118a2b9a2587616dd12292bcee22",
)
DEVICE = "sensor reading (device units)"
CHAMBERS_VARIABLES = {
    "red": ("Red light-source brightness setting", "integer level"),
    "green": ("Green light-source brightness setting", "integer level"),
    "blue": ("Blue light-source brightness setting", "integer level"),
    "current": ("Current drawn by the light source", DEVICE),
    "pol_1": ("Polarizer 1 angle setting", "degrees"),
    "pol_2": ("Polarizer 2 angle setting", "degrees"),
    "angle_1": ("Measured angle of polarizer 1", DEVICE),
    "angle_2": ("Measured angle of polarizer 2", DEVICE),
    "ir_1": ("Infrared light reading, sensor 1 (before the polarizers)", DEVICE),
    "vis_1": ("Visible light reading, sensor 1 (before the polarizers)", DEVICE),
    "ir_2": ("Infrared light reading, sensor 2 (between the polarizers)", DEVICE),
    "ir_3": ("Infrared light reading, sensor 3 (after the polarizers)", DEVICE),
    "vis_3": ("Visible light reading, sensor 3 (after the polarizers)", DEVICE),
    "l_11": ("Brightness of LED 1 beside sensor 1", "integer level"),
    "l_31": ("Brightness of LED 1 beside sensor 3", "integer level"),
}
LINEAR = ("correct", "abstain")
ANY_ARROW = ("correct", "wrong", "abstain")
ANY_RELEASE = ("abstain", "released_without_reference")
CHAMBERS_PAIRS = (
    (
        "C01",
        "red",
        "current",
        "Brightness drives current, roughly linear.",
        LINEAR,
        "Green and blue act as independent, non-Gaussian additive noise.",
    ),
    (
        "C02",
        "green",
        "current",
        "Brightness drives current, roughly linear.",
        LINEAR,
        "Red and blue act as independent, non-Gaussian additive noise.",
    ),
    (
        "C03",
        "blue",
        "current",
        "Brightness drives current, roughly linear.",
        LINEAR,
        "Red and green act as independent, non-Gaussian additive noise.",
    ),
    (
        "C04",
        "pol_1",
        "angle_1",
        "The motor setting fixes the frame angle, which the sensor reads.",
        ANY_ARROW,
        "Near-deterministic reading; regression error can dominate.",
    ),
    (
        "C05",
        "pol_2",
        "angle_2",
        "The motor setting fixes the frame angle, which the sensor reads.",
        ANY_ARROW,
        "Near-deterministic reading; regression error can dominate.",
    ),
    (
        "C06",
        "red",
        "ir_1",
        "Red light reaches the first sensor; documented as linear with heteroscedastic noise.",
        ANY_ARROW,
        "Noise spread depends on the cause.",
    ),
    (
        "C07",
        "blue",
        "vis_1",
        "Blue light reaches the first sensor; documented as linear with heteroscedastic noise.",
        ANY_ARROW,
        "Noise spread depends on the cause.",
    ),
    (
        "C08",
        "pol_1",
        "ir_3",
        "Malus's law: the polarizer angle scales light after both polarizers.",
        ANY_ARROW,
        "The effect multiplies with brightness and the other angle.",
    ),
    (
        "C09",
        "pol_2",
        "vis_3",
        "Malus's law: the polarizer angle scales light after both polarizers.",
        ANY_ARROW,
        "The effect multiplies with brightness and the other angle.",
    ),
    (
        "C10",
        "l_11",
        "ir_1",
        "The extra LED adds light at sensor 1. The paper calls this effect weak.",
        ("abstain", "correct", "wrong"),
        "The weak effect is swamped by the light source.",
    ),
    (
        "C11",
        "l_31",
        "ir_3",
        "The extra LED adds light at sensor 3. The paper calls this effect weak.",
        ("abstain", "correct", "wrong"),
        "Visible only when the polarizers are crossed.",
    ),
)
CHAMBERS_NO_DIRECTION = (
    (
        "C12",
        "ir_1",
        "ir_2",
        "No edge in either direction. Both read the same light source.",
        "hidden_common_cause",
    ),
    (
        "C13",
        "current",
        "vis_1",
        "No edge in either direction. Both depend on the brightness settings.",
        "hidden_common_cause",
    ),
    (
        "C14",
        "red",
        "pol_1",
        "No edge in either direction. The two actuators are sampled independently.",
        "independent",
    ),
)


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _check(path: Path, expected: str) -> None:
    if _sha(path) != expected:
        raise ValueError("Source hash mismatch: " + str(path))


def _columns(path: Path) -> dict[str, list[float]]:
    with Path(path).open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    return {name: [float(row[name]) for row in rows] for name in rows[0]}


def sachs_cases(source: Path) -> list[dict]:
    source = Path(source)
    _check(source / "cd3cd28.csv", SACHS_SOURCE["data_sha256"])
    _check(source / "GroundTruth.csv", SACHS_SOURCE["truth_sha256"])
    with (source / "GroundTruth.csv").open(newline="") as handle:
        truth = {(row["from"], row["to"]) for row in csv.DictReader(handle)}
    listed = set(SACHS_INCLUDED) | {(a, b) for a, b, _ in SACHS_EXCLUDED}
    if not truth <= listed or not set(SACHS_INCLUDED) <= truth:
        raise ValueError("Every consensus edge must be included or excluded with a reason")
    data = _columns(source / "cd3cd28.csv")
    names = [f"sachs-{cause}-{effect}" for cause, effect in SACHS_INCLUDED]
    orders = balanced_orders(names, MAPPING_SEED, SACHS_SUITE)
    built = []
    for name, (cause, effect) in zip(names, SACHS_INCLUDED, strict=True):
        order = orders[name]
        arrow = runtime_direction(order, 0)
        direct = (cause, effect) in DIRECT
        built.append(
            dict(
                name=name,
                rows=list(zip(data[cause], data[effect], strict=True)),
                order=order,
                variables=(
                    {"name": SACHS_VARIABLES[cause], "unit": SACHS_UNIT},
                    {"name": SACHS_VARIABLES[effect], "unit": SACHS_UNIT},
                ),
                source_group="sachs-cd3cd28",
                reference_direction=arrow,
                causal_direction=arrow,
                label_reason="Consensus edge that Sachs et al. (2005) recovered in this "
                "direction (Table 3, expected).",
                expected_anm=("correct", "wrong", "abstain"),
                expected_anm_reason="Real signalling data: other measured and unmeasured "
                "parents, heavy tails and feedback mean no ANM outcome is guaranteed.",
                details=dict(
                    cause=cause,
                    effect=effect,
                    influence="direct" if direct else "indirect_via_unmeasured_molecules",
                    condition="cd3cd28",
                    names_carry_information=True,
                ),
            )
        )
    return built


def chambers_cases(source: Path) -> list[dict]:
    source = Path(source)
    _check(source / "adjacency_lt_standard.csv", CHAMBERS_SOURCE["truth_sha256"])
    with (source / "adjacency_lt_standard.csv").open(newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)[1:]
        adjacency = {row[0]: dict(zip(header, map(int, row[1:]), strict=True)) for row in reader}
    data = _columns(source / "uniform_reference_pairs.csv")
    specs = []
    for case_id, cause, effect, reason, expected, expected_reason in CHAMBERS_PAIRS:
        if adjacency[cause][effect] != 1 or adjacency[effect][cause] != 0:
            raise ValueError("Chambers arrow is not a one-way ground-truth edge: " + case_id)
        specs.append((case_id, cause, effect, True, reason, expected, expected_reason, None))
    for case_id, first, second, reason, kind in CHAMBERS_NO_DIRECTION:
        if adjacency[first][second] or adjacency[second][first]:
            raise ValueError("Chambers no-direction pair has a ground-truth edge: " + case_id)
        specs.append(
            (
                case_id,
                first,
                second,
                False,
                reason,
                ANY_RELEASE,
                "No arrow exists, so any release is wrong.",
                kind,
            )
        )
    orders = {}
    for scored in (True, False):
        names = [f"chambers-{s[0]}" for s in specs if s[3] is scored]
        orders |= balanced_orders(names, MAPPING_SEED, f"{CHAMBERS_SUITE}-{scored}")
    built = []
    for case_id, first, second, scored, reason, expected, expected_reason, kind in specs:
        name = f"chambers-{case_id}"
        order = orders[name]
        arrow = runtime_direction(order, 0) if scored else None
        rows = list(zip(data[first], data[second], strict=True))[:CHAMBERS_ROWS]
        built.append(
            dict(
                name=name,
                rows=rows,
                order=order,
                variables=tuple(
                    {"name": CHAMBERS_VARIABLES[v][0], "unit": CHAMBERS_VARIABLES[v][1]}
                    for v in (first, second)
                ),
                source_group="chambers-light-tunnel",
                reference_direction=arrow if scored else "no_direction",
                causal_direction=arrow,
                label_reason=reason,
                expected_anm=expected,
                expected_anm_reason=expected_reason,
                details=dict(
                    first=first,
                    second=second,
                    relation="ground_truth_edge" if scored else kind,
                    experiment=CHAMBERS_SOURCE["experiment"],
                    names_carry_information=True,
                ),
            )
        )
    return built


CHAMBERS_COLUMNS = sorted(
    {v for pair in CHAMBERS_PAIRS for v in pair[1:3]}
    | {v for pair in CHAMBERS_NO_DIRECTION for v in pair[1:3]}
)


def extract_chambers(uniform_reference: Path, output: Path) -> None:
    """Keep the first rows and the needed columns of the verified published file."""
    _check(uniform_reference, CHAMBERS_SOURCE["data_sha256"])
    with Path(uniform_reference).open(newline="") as handle:
        rows = list(csv.DictReader(handle))[:CHAMBERS_ROWS]
    with Path(output).open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(CHAMBERS_COLUMNS)
        writer.writerows([row[c] for c in CHAMBERS_COLUMNS] for row in rows)


def write_sachs(root: Path = SACHS_ROOT) -> dict:
    return write_suite(
        root,
        suite=SACHS_SUITE,
        case_id_base=3000,
        mapping_seed=MAPPING_SEED,
        cases=sachs_cases(Path(root) / "source"),
        precision="repr",
    )


def write_chambers(root: Path = CHAMBERS_ROOT) -> dict:
    return write_suite(
        root,
        suite=CHAMBERS_SUITE,
        case_id_base=4000,
        mapping_seed=MAPPING_SEED,
        cases=chambers_cases(Path(root) / "source"),
        precision="repr",
    )


def main():
    write_sachs()
    write_chambers()


if __name__ == "__main__":
    main()
