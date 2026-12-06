"""Byte-level preservation of the vendored skills.

`tests/fixtures/skills-manifest.json` is generated from a commit of this
repository with `scripts/skills_manifest.py`, and covers every published file:
the ones moved from the TypeScript era and the ones added since. Comparing the
served catalog against it proves that a change to a published byte was
deliberate: an edit here is a vendoring change, which needs a `VENDOR.md` note
and a regenerated manifest.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from v_mcp.catalog import Catalog

EXPECTED_FILES = 114


def test_the_manifest_covers_every_published_file(catalog: Catalog, golden: dict) -> None:
    files = golden["files"]
    assert isinstance(files, dict)
    assert golden["file_count"] == EXPECTED_FILES
    assert set(files) == {f"{skill.name}/{entry.path}" for skill in catalog.skills for entry in skill.files}


def test_every_path_keeps_its_size_and_digest(catalog: Catalog, golden: dict) -> None:
    recorded = golden["files"]
    assert isinstance(recorded, dict)

    mismatches = []
    for skill in catalog.skills:
        for entry in skill.files:
            key = f"{skill.name}/{entry.path}"
            expected = recorded[key]
            data, _ = catalog.read(entry)
            digest = hashlib.sha256(data).hexdigest()
            if (digest, len(data)) != (expected["sha256"], expected["size"]):
                mismatches.append(key)

    assert mismatches == []


def test_no_file_was_added_or_dropped(skills_dir: Path, golden: dict) -> None:
    on_disk = {
        path.relative_to(skills_dir).as_posix()
        for path in skills_dir.rglob("*")
        if path.is_file() and not any(part.startswith(".") for part in path.parts)
    }
    assert on_disk == set(golden["files"])
