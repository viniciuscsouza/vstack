"""Copy the two upstream SDK modules into v_mcp._vendor with an attribution header.

Only one line changes in the server module (the shared-module import path); the
rest of both files is byte-identical to the upstream revision. Run this again to
re-vendor after a deliberate SDK bump, then re-run the test suite.

Usage:
    python scripts/vendor_skills_modules.py /path/to/checkout
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

REV = "77001c96f9507be0f4d009b83210a384a5e08bda"
REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "src" / "v_mcp" / "_vendor"

HEADER = """# Vendored from modelcontextprotocol/python-sdk @ {rev}
# Source: {source}
# License: MIT. See ATTRIBUTION.md in this directory.
# {edits}
"""

# (source path in the SDK, destination name, edits, note about the edits)
MODULES = [
    (
        "src/mcp/shared/skills.py",
        "shared_skills.py",
        [],
        "Body is upstream verbatim: no local edits.",
    ),
    (
        "src/mcp/server/skills.py",
        "server_skills.py",
        [
            (
                "from mcp.shared.skills import (",
                "from v_mcp._vendor.shared_skills import (  # local edit: vendored module",
            )
        ],
        "Only local edit: the shared-module import below points at the vendored copy.",
    ),
]


def _checkout_head(checkout: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(checkout), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"{checkout}: cannot read git revision ({exc})") from exc
    return out.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="path to a checkout of modelcontextprotocol/python-sdk")
    args = parser.parse_args()
    checkout = args.checkout

    head = _checkout_head(checkout)
    if head != REV:
        raise SystemExit(f"{checkout}: HEAD is {head}, expected the pinned revision {REV}; refusing to vendor")

    OUT.mkdir(parents=True, exist_ok=True)
    for source, name, edits, note in MODULES:
        text = (checkout / source).read_text(encoding="utf-8")
        for old, new in edits:
            if old not in text:
                raise SystemExit(f"{source}: expected to find {old!r}")
            text = text.replace(old, new, 1)
        header = HEADER.format(rev=REV, source=source, edits=note)
        tmp = OUT / (name + ".tmp")
        tmp.write_text(f"{header}\n{text}", encoding="utf-8")
        tmp.replace(OUT / name)
        print(f"vendored {source} -> {OUT / name}")


if __name__ == "__main__":
    main()
