"""Fail if any tracked file, including members of .gz/.zip/.tar archives, holds an API key.

Secret scanners often skip compressed archives, but this repo publishes run traces as
archives. Usage: ``uv run python scripts/check_no_secrets.py`` (also run in CI).
"""

import gzip
import io
import re
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

PATTERNS = (
    re.compile(rb"sk-(?:proj-)?[A-Za-z0-9_\-]{20,}"),
    re.compile(rb"xai-[A-Za-z0-9_\-]{20,}"),
    re.compile(rb"Bearer\s+(?!\[REDACTED\])[A-Za-z0-9_\-.]{20,}"),
)


def scan_bytes(name: str, data: bytes, hits: list[str], depth: int = 0) -> None:
    if depth > 3:
        return
    lowered = name.lower()
    try:
        if lowered.endswith((".tar.gz", ".tgz", ".tar")):
            with tarfile.open(fileobj=io.BytesIO(data)) as archive:
                for member in archive.getmembers():
                    if member.isfile():
                        content = archive.extractfile(member).read()
                        scan_bytes(f"{name}!{member.name}", content, hits, depth + 1)
            return
        if lowered.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                for member in archive.namelist():
                    scan_bytes(f"{name}!{member}", archive.read(member), hits, depth + 1)
            return
        if lowered.endswith(".gz"):
            scan_bytes(name[:-3], gzip.decompress(data), hits, depth + 1)
            return
    except (OSError, tarfile.TarError, zipfile.BadZipFile, EOFError) as exc:
        hits.append(f"{name}: could not open archive ({type(exc).__name__})")
        return
    for pattern in PATTERNS:
        if pattern.search(data):
            hits.append(f"{name}: matches {pattern.pattern.decode()}")


def main() -> int:
    files = subprocess.run(["git", "ls-files", "-z"], check=True, capture_output=True).stdout.split(
        b"\0"
    )
    hits: list[str] = []
    for raw in files:
        if not raw:
            continue
        path = Path(raw.decode())
        if path.is_file():
            scan_bytes(str(path), path.read_bytes(), hits)
    for hit in hits:
        print("SECRET? " + hit)
    print(f"Scanned {len([f for f in files if f])} tracked files; {len(hits)} findings")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
