# Protocol plumbing vendored from the official Python SDK

`shared_skills.py` and `server_skills.py` are copies of two modules that exist
in the `modelcontextprotocol/python-sdk` main branch but not in the published
`mcp` 2.3.0 wheel:

| Vendored file | Upstream path |
| :--- | :--- |
| `shared_skills.py` | `src/mcp/shared/skills.py` |
| `server_skills.py` | `src/mcp/server/skills.py` |

- Commit: `77001c96f9507be0f4d009b83210a384a5e08bda`
- License: MIT (same as the SDK)
- Local edits: one line in `server_skills.py`, the import of the shared module,
  which points at `v_mcp._vendor.shared_skills` instead of `mcp.shared.skills`.
  Both files carry a header naming the revision; the rest of the body is
  upstream verbatim.

They are vendored rather than fetched from git so `pip install v-mcp` resolves
from PyPI alone: the package pins `mcp==2.3.0` and carries the extension
plumbing itself. `scripts/vendor_skills_modules.py` re-copies both files from a
checkout of the pinned revision, so a deliberate SDK bump is a re-vendor plus a
full test run, not a hand edit.

Why not wait for the modules to ship in `mcp`: 2.3.0 already has
`mcp.server.extension` and `mcp.shared.extension` (the SEP-2133 extension
framework), but no `skills` module, so the extension cannot be declared without
these two files. FastMCP 4.2.7 was rejected: it serves skills to its own client
but does not declare the extension, so an independent `SkillsClient` reports
`supported: false`.
