"""The local working copies and the published catalog must not drift apart.

`.agents/skills/<name>` (what agents load inside this repo) and
`src/v_mcp/skills/<name>` (what the server publishes) intentionally mirror
each other for the shared skills. Nothing enforced that until it silently
stopped being true, so the equality is now a test.
"""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOCAL = REPO / ".agents" / "skills"
PUBLISHED = REPO / "src" / "v_mcp" / "skills"


def _files(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
        and path.suffix != ".pyc"
        and not any(
            part.startswith(".") or part == "__pycache__" for part in path.relative_to(root).parts
        )
    }


def test_shared_skills_are_identical_in_both_trees() -> None:
    local_names = {path.name for path in LOCAL.iterdir() if path.is_dir()}
    published_names = {path.name for path in PUBLISHED.iterdir() if path.is_dir()}
    shared = sorted(local_names & published_names)
    assert "hardmode" in shared, "the sync check must not pass vacuously"

    for name in shared:
        assert _files(PUBLISHED / name) == _files(LOCAL / name), name
