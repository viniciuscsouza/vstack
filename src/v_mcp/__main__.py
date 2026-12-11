"""`python -m v_mcp` runs the same stdio server as the `v-mcp` script."""

from __future__ import annotations

from v_mcp.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
