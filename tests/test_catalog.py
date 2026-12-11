"""The catalog: counts, manifest integrity, directory index and tamper detection."""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

import pytest

from v_mcp.catalog import Catalog, CatalogError, load_catalog

EXPECTED_FILES = {
    "cli-design": 3,
    "code-review": 3,
    "context-audit": 8,
    "frontend-design": 3,
    "hardmode": 90,
    "okf-open-knowledge-format": 7,
    "requirements": 3,
    "setup": 2,
    "software-design": 3,
}


def test_publishes_nine_skills_with_their_file_counts(catalog: Catalog) -> None:
    assert {skill.name: len(skill.files) for skill in catalog.skills} == EXPECTED_FILES
    assert sum(EXPECTED_FILES.values()) == 122
    assert len(catalog.files()) == 122


def test_entries_are_sorted_by_uri_and_include_the_manifest(catalog: Catalog) -> None:
    uris = [str(entry.uri) for entry in catalog.entries()]
    assert uris == sorted(uris)
    for skill in catalog.skills:
        published = {str(resource.uri) for resource in skill.entry.resources}
        assert skill.uri in published


def test_manifest_digest_matches_the_bytes_on_disk(catalog: Catalog, skills_dir: Path) -> None:
    for skill in catalog.skills:
        for entry in skill.files:
            data = (skills_dir / skill.name / entry.path).read_bytes()
            assert entry.size == len(data), entry.path
            assert entry.digest == "sha256:" + hashlib.sha256(data).hexdigest(), entry.path


def test_reads_match_the_published_digest(catalog: Catalog) -> None:
    for uri, entry in catalog.files().items():
        data, text = catalog.read(entry)
        assert "sha256:" + hashlib.sha256(data).hexdigest() == entry.digest, uri
        assert (text is not None) is entry.is_text, uri


def test_skill_lookup_is_by_exact_name(catalog: Catalog) -> None:
    assert catalog.skill("hardmode") is not None
    for name in ("HARDMODE", "hard", "", "../hardmode", "hardmode/"):
        assert catalog.skill(name) is None


def test_directory_index_lists_direct_children_only(catalog: Catalog) -> None:
    root = catalog.directory("skill://hardmode")
    assert root is not None
    uris = {str(item.uri) for item in root}
    assert "skill://hardmode/SKILL.md" in uris
    assert "skill://hardmode/worker.md" in uris
    assert "skill://hardmode/playbooks" in uris
    assert "skill://hardmode/playbooks/investigation.md" not in uris
    assert all(str(item.uri).startswith("skill://hardmode/") for item in root)

    nested = catalog.directory("skill://hardmode/playbooks")
    assert nested is not None
    assert {str(item.name) for item in nested} >= {"investigation.md"}
    assert all(str(item.uri).startswith("skill://hardmode/playbooks/") for item in nested)

    assert catalog.directory("skill://hardmode/worker.md") is None
    assert catalog.directory("skill://nope") is None


def test_mime_types_follow_the_extension(catalog: Catalog) -> None:
    manifest = catalog.file("skill://hardmode/SKILL.md")
    assert manifest is not None and manifest.mime_type == "text/markdown"
    script = catalog.file("skill://hardmode/scripts/validate-hardmode.sh")
    assert script is not None and script.mime_type == "application/x-sh"
    # No extension: the reference MIME table has nothing to match, but the
    # content is still UTF-8 and is served as text.
    watcher = catalog.file("skill://hardmode/scripts/watch-pr")
    assert watcher is not None and watcher.mime_type == "application/octet-stream"
    assert watcher.is_text is True


def test_a_file_edited_after_startup_is_refused(tmp_path: Path, skills_dir: Path) -> None:
    root = tmp_path / "skills"
    shutil.copytree(skills_dir / "requirements", root / "requirements")
    catalog = load_catalog(root)
    target = catalog.file("skill://requirements/SKILL.md")
    assert target is not None

    (root / "requirements" / "SKILL.md").write_text("---\nname: requirements\n", encoding="utf-8")
    with pytest.raises(CatalogError, match="changed since the catalog was loaded"):
        catalog.read(target)


@pytest.mark.parametrize(
    ("setup", "message"),
    [
        ({"SKILL.md": "# sem frontmatter\n"}, "must begin"),
        ({"SKILL.md": "---\nname: other\ndescription: x\n---\n"}, "must equal the folder name"),
        ({"SKILL.md": "---\nname: demo\n---\n"}, "non-empty description"),
    ],
)
def test_a_broken_skill_fails_loudly(tmp_path: Path, setup: dict[str, str], message: str) -> None:
    root = tmp_path / "skills"
    (root / "demo").mkdir(parents=True)
    for name, text in setup.items():
        (root / "demo" / name).write_text(text, encoding="utf-8")
    with pytest.raises(CatalogError, match=message):
        load_catalog(root)


def test_dot_files_and_nested_skill_folders_are_not_skills(tmp_path: Path) -> None:
    root = tmp_path / "skills"
    (root / ".hidden").mkdir(parents=True)
    (root / ".hidden" / "SKILL.md").write_text("---\nname: hidden\n---\n", encoding="utf-8")
    (root / "demo").mkdir()
    (root / "demo" / "SKILL.md").write_text('---\nname: demo\ndescription: "x"\n---\n', encoding="utf-8")
    (root / "demo" / ".DS_Store").write_bytes(b"junk")

    catalog = load_catalog(root)
    assert [skill.name for skill in catalog.skills] == ["demo"]
    assert [entry.path for entry in catalog.skills[0].files] == ["SKILL.md"]


def test_an_empty_directory_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(CatalogError, match="no skills found"):
        load_catalog(tmp_path)


def test_a_missing_directory_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(CatalogError, match="not found"):
        load_catalog(tmp_path / "missing")
