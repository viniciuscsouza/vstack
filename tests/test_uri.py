"""`skill://` URI construction."""

from __future__ import annotations

from v_mcp.uri import encode_segment, skill_uri


def test_manifest_uri_of_a_plain_name() -> None:
    assert skill_uri("hardmode", "SKILL.md") == "skill://hardmode/SKILL.md"


def test_nested_path_keeps_one_slash_per_segment() -> None:
    assert (
        skill_uri("hardmode", "playbooks", "investigation.md")
        == "skill://hardmode/playbooks/investigation.md"
    )


def test_segments_are_percent_encoded() -> None:
    assert skill_uri("demo", "a b.md") == "skill://demo/a%20b.md"
    assert skill_uri("demo", "café.md") == "skill://demo/caf%C3%A9.md"
    # `&` is in the reference encoder's safe set, so it stays literal.
    assert skill_uri("demo", "Q&A.md") == "skill://demo/Q&A.md"


def test_dot_segments_are_encoded_instead_of_kept() -> None:
    assert encode_segment("..") == "%2E%2E"
    assert encode_segment(".") == "%2E"
    assert skill_uri("demo", "..", "SKILL.md") == "skill://demo/%2E%2E/SKILL.md"
