"""Inspect a built wheel: what ships, and that nothing but Python + skills does.

Exits 1 when a TypeScript/JavaScript or HTTP-server module ships outside
`skills/`, so the check can gate a build instead of only informing a human.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path, PurePosixPath

HTTP_PACKAGES = {"starlette", "uvicorn", "sse"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path, help="path to the .whl file to inspect")
    args = parser.parse_args(argv)

    try:
        archive = zipfile.ZipFile(args.wheel)
    except (OSError, zipfile.BadZipFile) as exc:
        print(f"inspect_wheel: cannot read {args.wheel}: {exc}", file=sys.stderr)
        return 2

    with archive:
        names = sorted(archive.namelist())

    skills = [n for n in names if "/skills/" in n]
    code = [n for n in names if n not in skills]

    print(f"wheel: {args.wheel.name}")
    print(f"entries: {len(names)}  skill files: {len(skills)}  other: {len(code)}")
    print("other entries:")
    for name in code:
        print(f"  {name}")

    typescript = [
        n for n in names if n.endswith((".ts", ".tsx", ".js", ".mjs", ".cjs")) and "/skills/" not in n
    ]
    print("typescript/javascript in package:", typescript or "none")

    def is_http_module(name: str) -> bool:
        # Any path segment counts, so a module nested inside the package
        # (v_mcp/sse.py) is caught too. Segments are compared whole, after
        # stripping version suffixes, so "assets" never matches "sse".
        for part in PurePosixPath(name).parts:
            stem = part.split("-")[0].split(".")[0]
            if stem in HTTP_PACKAGES:
                return True
        return False

    http_modules = [n for n in code if is_http_module(n)]
    print("http server modules:", http_modules or "none")

    return 1 if typescript or http_modules else 0


if __name__ == "__main__":
    raise SystemExit(main())
