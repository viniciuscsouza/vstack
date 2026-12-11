"""End-to-end over stdio against the real process.

Two eras are exercised, because they expose different surfaces:

* legacy (`initialize`, protocol 2025-11-25): the server re-advertises
  `capabilities.extensions` because `mcp` 2.3.0 sieves it out of the legacy
  handshake and current hosts only speak this era. Both the extension and the
  fallback tools are exercised.
* modern (`server/discover`, protocol 2026-07-28): the Skills extension is
  declared by the SDK and `skills/list` / `skills/get` / `resources/read` /
  `resources/directory/read` are served.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from rpc import StdioServer

from v_mcp import __version__

pytestmark = [pytest.mark.wire, pytest.mark.slow]

EXT_ID = "io.modelcontextprotocol/skills"


@pytest.fixture(scope="module")
def legacy():
    with StdioServer() as server:
        server.initialize_legacy()
        yield server


@pytest.fixture(scope="module")
def modern():
    with StdioServer() as server:
        server.discover_modern()
        yield server


# -- legacy ---------------------------------------------------------------


def test_initialize_reports_the_server_and_its_surfaces(legacy: StdioServer) -> None:
    result = legacy.initialize_result
    assert result["serverInfo"]["name"] == "v-mcp"
    assert result["serverInfo"]["version"] == __version__
    assert result["protocolVersion"] == "2025-11-25"
    assert "tools" in result["capabilities"]
    assert "resources" in result["capabilities"]
    assert result["capabilities"]["extensions"] == {EXT_ID: {"directoryRead": True}}


def test_legacy_extension_serves_the_catalog(legacy: StdioServer, expected_counts: dict[str, int]) -> None:
    listing = legacy.request("skills/list")
    assert {entry["frontmatter"]["name"]: len(entry["resources"]) for entry in listing["skills"]} == expected_counts

    read = legacy.request("resources/read", {"uri": "skill://hardmode/SKILL.md"})
    assert read["contents"][0]["text"].startswith("---\nname: hardmode\n")


def test_legacy_tools_are_read_only_and_named_for_the_host(legacy: StdioServer) -> None:
    tools = legacy.request("tools/list")["tools"]
    assert sorted(tool["name"] for tool in tools) == ["list_skills", "read_skill", "read_skill_file"]
    for tool in tools:
        assert tool["description"].strip()
        annotations = tool["annotations"]
        assert annotations["readOnlyHint"] is True
        assert annotations["destructiveHint"] is False
        assert annotations["title"].strip()


def test_legacy_list_skills_matches_the_catalog(legacy: StdioServer, expected_counts: dict[str, int]) -> None:
    result = legacy.call_tool("list_skills", {})
    assert result["isError"] is not True
    catalog = json.loads(result["content"][0]["text"])
    assert {item["name"]: item["files"] for item in catalog} == expected_counts
    assert len(catalog) == len(expected_counts)
    for item in catalog:
        assert item["uri"] == f"skill://{item['name']}/SKILL.md"


def test_legacy_reads_every_published_file_with_matching_bytes(
    legacy: StdioServer, expected_counts: dict[str, int]
) -> None:
    catalog = json.loads(legacy.call_tool("list_skills", {})["content"][0]["text"])
    checked = 0
    for item in catalog:
        manifest = json.loads(legacy.call_tool("read_skill", {"name": item["name"]})["content"][0]["text"])
        assert len(manifest["files"]) == expected_counts[item["name"]]
        for file in manifest["files"]:
            payload = legacy.call_tool("read_skill_file", {"uri": file["uri"]})
            assert payload.get("isError") is not True, file["uri"]
            body = json.loads(payload["content"][0]["text"])
            data = body["content"].encode("utf-8")
            assert len(data) == file["size"], file["uri"]
            assert "sha256:" + hashlib.sha256(data).hexdigest() == file["digest"], file["uri"]
            checked += 1
    assert checked == sum(expected_counts.values())


@pytest.mark.parametrize(
    "uri",
    [
        "skill://hardmode/../package.json",
        "skill://hardmode/missing.md",
        "skill://hardmode/playbooks",
        "skill://other/SKILL.md",
        "file:///etc/passwd",
        "../src/v_mcp/skills/hardmode/SKILL.md",
    ],
)
def test_legacy_refuses_any_uri_outside_the_catalog(legacy: StdioServer, uri: str) -> None:
    result = legacy.call_tool("read_skill_file", {"uri": uri})
    assert result["isError"] is True
    assert "não é um arquivo publicado" in result["content"][0]["text"] or "pasta" in result["content"][0]["text"]


@pytest.mark.parametrize("name", ["nope", "", "HARDMODE", "../hardmode"])
def test_legacy_refuses_unknown_skill_names(legacy: StdioServer, name: str) -> None:
    result = legacy.call_tool("read_skill", {"name": name})
    assert result["isError"] is True


# -- modern ---------------------------------------------------------------


def test_discover_declares_the_skills_extension(modern: StdioServer) -> None:
    result = modern.discover_result
    assert result["capabilities"]["extensions"] == {EXT_ID: {"directoryRead": True}}
    assert result["capabilities"]["resources"]["listChanged"] is True
    assert result["capabilities"]["tools"]["listChanged"] is True
    assert result["cacheScope"] == "private"


def test_skills_list_carries_the_full_manifest(modern: StdioServer, expected_counts: dict[str, int]) -> None:
    result = modern.modern("skills/list")
    assert result["resultType"] == "complete"
    assert result["ttlMs"] == 0
    assert result["cacheScope"] == "private"

    entries = result["skills"]
    assert {entry["frontmatter"]["name"]: len(entry["resources"]) for entry in entries} == expected_counts
    assert sum(len(entry["resources"]) for entry in entries) == sum(expected_counts.values())
    for entry in entries:
        published = [resource["uri"] for resource in entry["resources"]]
        assert published == sorted(published)
        assert entry["uri"] in published
        for resource in entry["resources"]:
            assert resource["digest"].startswith("sha256:")
            assert resource["size"] >= 0


def test_skills_get_returns_the_same_entry(modern: StdioServer) -> None:
    entries = modern.modern("skills/list")["skills"]
    for entry in entries:
        result = modern.modern("skills/get", {"uri": entry["uri"]})
        assert result["skill"] == entry

    with pytest.raises(AssertionError):
        modern.modern("skills/get", {"uri": "skill://nope/SKILL.md"})


def test_resources_read_returns_verified_bytes_for_every_file(
    modern: StdioServer, expected_counts: dict[str, int]
) -> None:
    entries = modern.modern("skills/list")["skills"]
    checked = 0
    for entry in entries:
        for resource in entry["resources"]:
            result = modern.modern("resources/read", {"uri": resource["uri"]})
            contents = result["contents"]
            assert len(contents) == 1, resource["uri"]
            assert contents[0]["uri"] == resource["uri"]
            data = contents[0]["text"].encode("utf-8")
            assert len(data) == resource["size"], resource["uri"]
            assert "sha256:" + hashlib.sha256(data).hexdigest() == resource["digest"], resource["uri"]
            checked += 1
    assert checked == sum(expected_counts.values())


def test_directory_read_lists_direct_children(modern: StdioServer) -> None:
    root = modern.modern("resources/directory/read", {"uri": "skill://hardmode"})
    uris = {item["uri"] for item in root["resources"]}
    assert "skill://hardmode/SKILL.md" in uris
    assert "skill://hardmode/playbooks" in uris
    assert "skill://hardmode/playbooks/investigation.md" not in uris
    assert {
        item["mimeType"] for item in root["resources"] if item["uri"] == "skill://hardmode/playbooks"
    } == {"inode/directory"}

    nested = modern.modern("resources/directory/read", {"uri": "skill://hardmode/playbooks"})
    assert nested["resources"]
    assert all(item["uri"].startswith("skill://hardmode/playbooks/") for item in nested["resources"])

    with pytest.raises(AssertionError):
        modern.modern("resources/directory/read", {"uri": "skill://nope"})
    with pytest.raises(AssertionError):
        modern.modern("resources/directory/read", {"uri": "skill://hardmode/worker.md"})


def test_a_cursor_this_server_never_issues_is_rejected(modern: StdioServer) -> None:
    with pytest.raises(AssertionError, match="página"):
        modern.modern("skills/list", {"cursor": "after:skill://hardmode/SKILL.md"})
    with pytest.raises(AssertionError, match="página"):
        modern.modern(
            "resources/directory/read", {"uri": "skill://hardmode", "cursor": "after:skill://hardmode/SKILL.md"}
        )


def test_reading_a_directory_as_a_resource_says_so(modern: StdioServer) -> None:
    with pytest.raises(AssertionError, match="pasta"):
        modern.modern("resources/read", {"uri": "skill://hardmode/playbooks"})


# -- both eras ------------------------------------------------------------


def test_stdout_only_carries_json_rpc(legacy: StdioServer, modern: StdioServer) -> None:
    for server in (legacy, modern):
        assert server.stdout_lines
        for line in server.stdout_lines:
            assert json.loads(line)["jsonrpc"] == "2.0", line


def _tampered_requirements(tmp_path: Path, skills_dir: Path) -> Path:
    root = tmp_path / "skills"
    shutil.copytree(skills_dir / "requirements", root / "requirements")
    return root


def test_a_tampered_file_is_a_legible_tool_error(tmp_path: Path, skills_dir: Path) -> None:
    root = _tampered_requirements(tmp_path, skills_dir)
    with StdioServer("--skills-dir", str(root)) as server:
        server.initialize_legacy()
        (root / "requirements" / "SKILL.md").write_text(
            "---\nname: requirements\ndescription: adulterado\n---\ncorpo novo\n", encoding="utf-8"
        )
        result = server.call_tool("read_skill_file", {"uri": "skill://requirements/SKILL.md"})
        assert result["isError"] is True
        text = result["content"][0]["text"]
        assert "changed since the catalog was loaded" in text
        assert str(tmp_path) not in text


def test_a_tampered_file_is_an_internal_error_for_resources(tmp_path: Path, skills_dir: Path) -> None:
    root = _tampered_requirements(tmp_path, skills_dir)
    with StdioServer("--skills-dir", str(root)) as server:
        server.discover_modern()
        (root / "requirements" / "SKILL.md").write_text(
            "---\nname: requirements\ndescription: adulterado\n---\ncorpo novo\n", encoding="utf-8"
        )
        with pytest.raises(AssertionError, match="changed since the catalog was loaded"):
            server.modern("resources/read", {"uri": "skill://requirements/SKILL.md"})
