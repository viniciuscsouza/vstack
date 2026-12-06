"""Shared fixtures: the real vendored catalog and the golden manifest."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from v_mcp.catalog import Catalog, load_catalog

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "src" / "v_mcp" / "skills"
MANIFEST = Path(__file__).resolve().parent / "fixtures" / "skills-manifest.json"


@pytest.fixture(scope="session")
def skills_dir() -> Path:
    return SKILLS


@pytest.fixture(scope="session")
def catalog(skills_dir: Path) -> Catalog:
    return load_catalog(skills_dir)


@pytest.fixture(scope="session")
def golden() -> dict[str, object]:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))
