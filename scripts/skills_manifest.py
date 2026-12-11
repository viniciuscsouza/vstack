#!/usr/bin/env python3
"""Build the byte-level golden manifest of the vendored skills.

The manifest is generated from a git revision, so it is an independent record
of what the catalog must still serve: one entry per file with its path, byte
size and SHA-256. `tests/test_skills_preserved.py` compares the loaded catalog
against it.

Usage:
    uv run python scripts/skills_manifest.py --rev HEAD --prefix src/v_mcp/skills --out tests/fixtures/skills-manifest.json

With `--worktree` the manifest is built from the files on disk instead of a
git revision, which is how a not-yet-committed catalog gets recorded; the
recorded revision is then HEAD plus a `-worktree` suffix.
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
    resolved = git("rev-parse", f"{rev}^{{commit}}").decode().strip()
    files: dict[str, dict[str, object]] = {}
    for path in tree_paths(resolved, prefix):
        data = git("cat-file", "blob", f"{resolved}:{path}")
        rel = path[len(prefix) + 1 :]
        files[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    return {
        "source_rev": resolved,
        "source_prefix": prefix,
        "file_count": len(files),
        "files": files,
    }


def build_worktree(prefix: str) -> dict[str, object]:
    root = REPO / prefix
    head = git("rev-parse", "HEAD").decode().strip()
    files: dict[str, dict[str, object]] = {}
    for path in sorted(root.rglob("*")):
        relative_parts = path.relative_to(root).parts
        if not path.is_file() or path.is_symlink():
            continue
        if any(part.startswith(".") or part == "__pycache__" for part in relative_parts):
            continue
        if path.suffix == ".pyc":
            continue
        data = path.read_bytes()
        rel = "/".join(relative_parts)
        files[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    return {
        "source_rev": head + "-worktree",
        "source_prefix": prefix,
        "file_count": len(files),
        "files": files,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rev", help="git revision to record")
    parser.add_argument("--worktree", action="store_true", help="build from the files on disk under --prefix")
    parser.add_argument("--prefix", default="src/v_mcp/skills", help="directory inside the revision or working tree")
    parser.add_argument("--out", required=True, help="manifest path to write, inside the repository")
    args = parser.parse_args()

    if bool(args.rev) == bool(args.worktree):
        parser.error("pass exactly one of --rev or --worktree")

    prefix = args.prefix.strip("/")
    if not prefix:
        parser.error("--prefix must not be empty")

    out = (REPO / args.out).resolve()
    if not out.is_relative_to(REPO):
        parser.error(f"--out must stay inside the repository: {args.out}")

    if args.worktree:
        manifest = build_worktree(prefix)
        source = f"worktree:{prefix}"
    else:
        manifest = build(args.rev, prefix)
        source = f"{manifest['source_rev']}:{prefix}"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out} with {manifest['file_count']} files from {source}")


if __name__ == "__main__":
    main()
