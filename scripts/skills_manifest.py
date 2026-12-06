#!/usr/bin/env python3
"""Build the byte-level golden manifest of the vendored skills.

The manifest is generated from a git revision that predates the Python port, so
it is an independent record of what the catalog must still serve: one entry per
file with its path, byte size and SHA-256. `tests/test_skills_preserved.py`
compares the loaded catalog against it.

Usage:
    uv run python scripts/skills_manifest.py --rev eae7990 --out tests/fixtures/skills-manifest.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=REPO, check=True, capture_output=True).stdout


def tree_paths(rev: str, prefix: str) -> list[str]:
    out = git("ls-tree", "-r", "--name-only", "-z", rev, "--", prefix)
    return sorted(p for p in out.decode().split("\0") if p)


def build(rev: str, prefix: str) -> dict[str, object]:
    files: dict[str, dict[str, object]] = {}
    for path in tree_paths(rev, prefix):
        data = git("cat-file", "blob", f"{rev}:{path}")
        rel = path[len(prefix) + 1 :]
        files[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    return {
        "source_rev": rev,
        "source_prefix": prefix,
        "file_count": len(files),
        "files": files,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rev", required=True, help="git revision to record")
    parser.add_argument("--prefix", default="skills", help="directory inside that revision")
    parser.add_argument("--out", required=True, help="manifest path to write")
    args = parser.parse_args()

    manifest = build(args.rev, args.prefix)
    out = REPO / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out} with {manifest['file_count']} files from {args.rev}:{args.prefix}")


if __name__ == "__main__":
    main()
