"""Publish and replay saved Track B records without inference or numerical fitting.

Original manifests stay unchanged. A separate ledger distinguishes published byte
hashes from original identities for native responses with omitted ciphertext.
Replay restores acquisition sources only inside a temporary tree.
"""

import argparse
import gzip
import hashlib
import importlib.util
import io
import json
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
from collections import defaultdict
from pathlib import Path, PurePosixPath
from unittest.mock import patch

BASE = "artifacts/controlled-gpt-baselines-20261209-01"
PILOT = "artifacts/controlled-gpt-pilot-20261208-01"
ROUTING = "artifacts/cached-reliability-routing-20261209-01"
CHECKER = "artifacts/checker-gpt-replay-20261209-01"
CONSOLIDATION = "artifacts/track-b-final-consolidation-20261209-01"
PUBLICATION = "artifacts/track-b-publication-20261209-01"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def safe_name(name):
    path = PurePosixPath(name)
    require(bool(name) and not path.is_absolute() and ".." not in path.parts, "unsafe member")
    require(str(path) == name and "\\" not in name, "unsafe member")
    return path


def sanitize_native(data):
    original = json.loads(data)
    body = json.loads(original["body"])
    omissions = []
    for i, item in enumerate(body.get("output", [])):
        if "encrypted_content" in item:
            value = item.pop("encrypted_content")
            require(isinstance(value, str), "unexpected encrypted content")
            omissions.append(
                dict(
                    path=f"body.output.{i}.encrypted_content",
                    sha256=digest(value.encode()),
                    bytes=len(value.encode()),
                )
            )
    if not omissions:
        return data, []
    original["body"] = json.dumps(body, sort_keys=True)
    return encoded(original), omissions


def publish(repository, roots, output):
    repository, output = Path(repository), Path(output)
    output.mkdir(parents=True, exist_ok=False)
    files, redactions = {}, {}
    for root in roots:
        safe_name(root)
        directory = repository / root
        require(directory.is_dir() and not directory.is_symlink(), "invalid source directory")
        manifest = directory / "SHA256SUMS.json"
        if manifest.exists():
            for name, expected in read(manifest).items():
                safe_name(name)
                require(
                    digest((directory / name).read_bytes()) == expected, "original manifest changed"
                )
        for path in sorted(directory.rglob("*")):
            require(not path.is_symlink(), "source symlink prohibited")
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            name = path.relative_to(repository).as_posix()
            require(name not in files, "duplicate source member")
            original = path.read_bytes()
            public, omissions = (
                sanitize_native(original) if "/provider-native/" in name else (original, [])
            )
            files[name] = public
            if omissions:
                redactions[name] = dict(
                    original_sha256=digest(original),
                    published_sha256=digest(public),
                    omitted_fields=omissions,
                )
    ledger = dict(version="track-b-publication-v1", redactions=redactions)
    files["_publication/ledger.json"] = encoded(ledger)
    files["_publication/SHA256SUMS.json"] = encoded({n: digest(b) for n, b in files.items()})
    archive = output / "run-records.tar.gz"
    with archive.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as zipped:
        with tarfile.open(fileobj=zipped, mode="w") as stream:
            for name, data in sorted(files.items()):
                info = tarfile.TarInfo(name)
                info.size, info.mode = len(data), 0o644
                stream.addfile(info, io.BytesIO(data))
    result = dict(
        version="track-b-publication-v1",
        archive=archive.name,
        sha256=digest(archive.read_bytes()),
        size_bytes=archive.stat().st_size,
        file_count=len(files),
        roots=roots,
        redacted_response_files=len(redactions),
        note=(
            "Only provider-encrypted fields omitted; "
            "originals and scientific configurations unchanged."
        ),
    )
    (output / "archive-manifest.json").write_bytes(encoded(result))
    return result


def unpack(publication, destination):
    publication, destination = Path(publication), Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    outer = read(publication / "archive-manifest.json")
    require(outer["archive"] == "run-records.tar.gz", "unexpected archive name")
    archive = publication / outer["archive"]
    require(digest(archive.read_bytes()) == outer["sha256"], "archive hash mismatch")
    payloads = {}
    with tarfile.open(archive) as stream:
        members = stream.getmembers()
        require(len(members) <= 10000, "archive too large")
        require(sum(m.size for m in members) <= 256 * 1024 * 1024, "archive too large")
        for member in members:
            safe_name(member.name)
            require(
                member.isfile() and member.name not in payloads, "unsafe member type or duplicate"
            )
            payloads[member.name] = stream.extractfile(member).read()
    checks = json.loads(payloads["_publication/SHA256SUMS.json"])
    require(
        set(checks) | {"_publication/SHA256SUMS.json"} == set(payloads), "manifest member mismatch"
    )
    require(all(digest(payloads[n]) == h for n, h in checks.items()), "member hash mismatch")
    ledger = json.loads(payloads["_publication/ledger.json"])
    require(ledger["version"] == "track-b-publication-v1", "unsupported ledger")
    for name, entry in ledger["redactions"].items():
        require("/provider-native/" in name, "invalid redaction target")
        require(digest(payloads[name]) == entry["published_sha256"], "redaction hash mismatch")
        require(sanitize_native(payloads[name])[1] == [], "ciphertext remains")
    destination.mkdir(parents=True)
    for name, data in payloads.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return ledger


def original_identity(tree, ledger, name):
    """Return recorded identity only after verifying the published bytes again.

    A redacted original cannot be reconstructed. This ledger-backed identity is
    used solely to compare historical parent references, never a byte-equality
    claim for omitted ciphertext. Unchanged files use their actual byte hash.
    """
    actual = digest((tree / name).read_bytes())
    entry = ledger["redactions"].get(name)
    if entry:
        require(actual == entry["published_sha256"], "published response changed")
        return entry["original_sha256"]
    return actual


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def routing_metrics(source_rows, actions):
    """Reconstruct all five conditions from baseline outputs and frozen actions."""
    from causalbridge.evaluation.scoring import score_controlled

    cases = {}
    for row in source_rows:
        case = cases.setdefault(row["case_id"], {})
        require(row["baseline"] not in case, "duplicate baseline row")
        case[row["baseline"]] = row
    require(set(cases) == set(actions), "policy case roster differs")
    groups = defaultdict(list)
    for cid, parents in cases.items():
        require(set(parents) == {"ANM", "E3", "E4"}, "baseline conditions missing")
        require(actions[cid] in {"retain", "withhold"}, "invalid policy action")
        flagged = actions[cid] == "withhold"
        derived = [
            dict(parents[name], condition=name, policy_abstention=False)
            for name in ("ANM", "E3", "E4")
        ]
        screened = dict(parents["ANM"], condition="screened_ANM", policy_abstention=flagged)
        if flagged:
            require(
                not screened["failure"] and screened["direction"] is not None,
                "cannot screen unavailable method direction",
            )
            screened["direction"] = None
        routed = dict(
            parents["E3" if flagged else "E4"], condition="cached_policy", policy_abstention=False
        )
        for row in [*derived, screened, routed]:
            if row["scored"]:
                groups[row["stratum"], row["condition"]].append(row)
    result = []
    for (stratum, condition), group in groups.items():
        counts = score_controlled(group)
        result.append(
            dict(
                stratum=stratum,
                condition=condition,
                n=counts["case_count"],
                correct=counts["correct_count"],
                wrong=counts["wrong_count"],
                abstained=counts["abstention_count"],
                correct_control_abstentions=counts["correct_abstention_count"],
                failures=counts["failure_count"],
                policy_abstentions=sum(r["policy_abstention"] for r in group),
                **{
                    k: counts[k]
                    for k in ("correct_yield", "wrong_yield", "coverage", "selective_accuracy")
                },
                control_violations=sum(
                    r["reference"] == "no_direction"
                    and r["direction"] is not None
                    and not r["failure"]
                    for r in group
                ),
            )
        )
    return result


def worker(tree, output):
    """Runs in a fresh interpreter with the exact acquisition source snapshot."""
    tree, output = Path(tree).resolve(), Path(output).resolve()
    ledger = read(tree / "_publication/ledger.json")
    sys.path.insert(0, str(tree / "src"))
    from causalbridge.discovery import anm
    from causalbridge.evaluation import controlled_baselines as full
    from causalbridge.evaluation import controlled_pilot as pilot
    from causalbridge.evaluation import integration
    from causalbridge.llm.responses_adapter import ResponsesAdapter

    def identity(path):
        path = Path(path).resolve()
        return original_identity(tree, ledger, path.relative_to(tree).as_posix())

    # Only this publication adapter resolves declared redactions to their
    # historical identities. The frozen implementations/manifests aren't edited.
    with (
        patch.object(socket, "socket", side_effect=AssertionError("network prohibited")),
        patch.object(anm, "execute_anm_request", side_effect=AssertionError("fits prohibited")),
        patch.object(
            integration, "execute_anm_request", side_effect=AssertionError("fits prohibited")
        ),
        patch.object(ResponsesAdapter, "generate", side_effect=AssertionError("API prohibited")),
        patch.object(pilot, "file_hash", side_effect=identity),
    ):
        verification = full.verify(BASE)
        saved = {
            n: read(tree / BASE / n)
            for n in (
                "metrics.json",
                "case-results.json",
                "paired-transitions.json",
                "summary.json",
            )
        }
        baseline_output = output / "baseline"
        baseline_output.mkdir()
        with patch.object(
            pilot,
            "write",
            side_effect=lambda path, value: (baseline_output / Path(path).name).write_bytes(
                encoded(value)
            ),
        ):
            full.analyze(BASE)
        require(
            all(read(baseline_output / n) == value for n, value in saved.items()),
            "baseline replay differs",
        )
        # The original cached compatibility record binds every consumed input.
        compat = read(tree / ROUTING / "compatibility.json")
        require(compat["compatible_for_cached_decision_transfer"], "incompatible policy")
        require(
            all(identity(n) == h for n, h in compat["input_hashes"].items()), "policy input changed"
        )
        source = {(r["case_id"], r["baseline"]): r for r in saved["case-results.json"]}
        routes = read(tree / ROUTING / "routing-manifest.json")
        actions = {r["case_id"]: r for r in compat["records"]}
        policy_rows = read(tree / ROUTING / "case-results.json")
        for row in policy_rows:
            if row["condition"] == "cached_policy":
                route = next(r for r in routes if r["case_id"] == row["case_id"])
                arm = "E3" if actions[row["case_id"]]["action"] == "withhold" else "E4"
                require(route["selected_arm"] == arm, "routing selection changed")
                parent = source[row["case_id"], arm]
                require(
                    (row["direction"], row["failure"]) == (parent["direction"], parent["failure"]),
                    "routed output changed",
                )
                require(
                    identity(route["source_prediction"]) == route["source_prediction_sha256"],
                    "parent changed",
                )
                require(
                    identity(route["native_response_path"]) == route["native_response_sha256"],
                    "native identity changed",
                )
        replayed_routing = routing_metrics(
            saved["case-results.json"], {cid: action["action"] for cid, action in actions.items()}
        )
        require(
            replayed_routing == read(tree / ROUTING / "metrics.json"),
            "policy counts or metrics differ",
        )
        checker = load_module("saved_checker_replay", tree / CHECKER / "replay.py")
        checker.sha = identity
        checker.run(output / "checker")
        for path in (tree / CHECKER / "results").iterdir():
            require(
                (output / "checker" / path.name).read_bytes() == path.read_bytes(),
                "checker replay differs",
            )
        (output / "baseline-metrics.json").write_bytes(encoded(saved["metrics.json"]))
        (output / "routing-metrics.json").write_bytes(encoded(replayed_routing))
        (output / "summary.json").write_bytes(
            encoded(
                dict(
                    baseline_verification=verification,
                    archived_source_files=81,
                    baseline_response_cells=196,
                    routing_case_rows=98,
                    checker_unique_checks=113,
                    baseline_reproduced=True,
                    routing_reproduced=True,
                    checker_outputs_byte_identical=True,
                    new_api_calls=0,
                    new_anm_fits=0,
                    new_diagnostics=0,
                    redacted_response_files=len(ledger["redactions"]),
                    identity_scope=(
                        "Unchanged bytes verified directly; omitted ciphertext identities "
                        "use the publication ledger."
                    ),
                )
            )
        )


def replay(repository, publication, output):
    repository, publication, output = (
        Path(repository).resolve(),
        Path(publication).resolve(),
        Path(output).resolve(),
    )
    # Archived Python is executable code, not sandboxed data. Only the archive
    # pinned by the caller's trusted checkout may reach source restoration/import.
    trusted = read(repository / PUBLICATION / "archive-manifest.json")
    require(
        digest((publication / "run-records.tar.gz").read_bytes()) == trusted["sha256"],
        "publication does not match trusted archive",
    )
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="track-b-frozen-replay-") as directory:
        tree = Path(directory) / "tree"
        unpack(publication, tree)
        freeze = read(tree / BASE / "freeze.json")
        for name, expected in freeze["sources"].items():
            safe_name(name)
            source = tree / BASE / "source-snapshot" / name
            require(digest(source.read_bytes()) == expected, "frozen source changed")
            target = tree / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        # Copy only hash-bound dependencies needed by the historical source and
        # saved compatibility check. Never copy the caller's .env or local runs.
        dependencies = dict(read(tree / ROUTING / "compatibility.json")["input_hashes"])
        for dataset in read(tree / BASE / "protocol.json")["datasets"].values():
            dependencies.update(dataset)
        for name, expected in dependencies.items():
            safe_name(name)
            target = tree / name
            if target.exists():
                require(digest(target.read_bytes()) == expected, "bundled dependency changed")
                continue
            source = repository / name
            require(digest(source.read_bytes()) == expected, "repository dependency changed")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        subprocess.run(
            [
                sys.executable,
                "-I",
                str(Path(__file__).resolve()),
                "_worker",
                "--tree",
                str(tree),
                "--output",
                str(output),
            ],
            cwd=tree,
            check=True,
        )
    return read(output / "summary.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("publish", "replay", "_worker"))
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    parser.add_argument("--publication", type=Path, default=Path(PUBLICATION))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tree", type=Path)
    args = parser.parse_args()
    if args.action == "publish":
        result = publish(
            args.repository, [BASE, PILOT, ROUTING, CHECKER, CONSOLIDATION], args.output
        )
    elif args.action == "replay":
        result = replay(args.repository, args.publication, args.output)
    else:
        worker(args.tree, args.output)
        return
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
