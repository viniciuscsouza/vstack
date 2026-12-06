"""Copy the two upstream SDK modules into v_mcp._vendor with an attribution header.

Only one line changes in the server module (the shared-module import path); the
rest of both files is byte-identical to the upstream revision. Run this again to
re-vendor after a deliberate SDK bump, then re-run the test suite.

Usage:
    python scripts/vendor_skills_modules.py /path/to/checkout
"""

from __future__ import annotations

import sys
from pathlib import Path

REV = "77001c96f9507be0f4d009b83210a384a5e08bda"
REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "src" / "v_mcp" / "_vendor"

HEADER = """# Vendored from modelcontextprotocol/python-sdk @ {rev}
# Source: {source}
# License: MIT. See ATTRIBUTION.md in this directory.
# {edits}
"""

# (source path in the SDK, destination name, extra edits)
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


def main() -> None:
    checkout = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if checkout is None:
        print("usage: vendor_skills_modules.py <path-to-python-sdk-checkout>", file=sys.stderr)
        raise SystemExit(2)

    OUT.mkdir(parents=True, exist_ok=True)
    for source, name, edits, note in MODULES:
        text = (checkout / source).read_text(encoding="utf-8")
        for old, new in edits:
            if old not in text:
                raise SystemExit(f"{source}: expected to find {old!r}")
            text = text.replace(old, new, 1)
        header = HEADER.format(rev=REV, source=source, edits=note)
        (OUT / name).write_text(f"{header}\n{text}", encoding="utf-8")
        print(f"vendored {source} -> {OUT / name}")


if __name__ == "__main__":
    main()
