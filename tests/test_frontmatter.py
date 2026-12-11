"""`SKILL.md` frontmatter parsing: shape, typing and refusals."""

from __future__ import annotations

from pathlib import Path

import pytest

from v_mcp.frontmatter import FrontmatterError, parse_frontmatter, split_markdown

SKILLS = Path(__file__).resolve().parent.parent / "src" / "v_mcp" / "skills"

def _skill_names() -> list[str]:
    return sorted(
        path.parent.name for path in SKILLS.glob("*/SKILL.md") if path.is_file()
    )


EXPECTED_NAMES = _skill_names()


def test_every_vendored_skill_declares_its_folder_name() -> None:
    for name in EXPECTED_NAMES:
        text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(text)
        assert frontmatter["name"] == name
        assert isinstance(frontmatter["description"], str)
        assert frontmatter["description"].strip()


def test_metadata_is_a_string_map() -> None:
    for name in EXPECTED_NAMES:
        text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        metadata = parse_frontmatter(text).get("metadata")
        if metadata is None:
            continue
        assert isinstance(metadata, dict), name
        assert all(isinstance(value, str) for value in metadata.values()), name


def test_body_keeps_the_markdown_after_the_closing_marker() -> None:
    _, body = split_markdown('---\nname: demo\ndescription: "x"\n---\n\n# Demo\n')
    assert body == "\n# Demo\n"


def test_values_are_json_representable() -> None:
    frontmatter = parse_frontmatter(
        "---\nname: demo\ndescription: x\nversion: 1.0.0\ncount: 3\nflag: true\nlist: [a, b]\n---\n"
    )
    assert frontmatter == {
        "name": "demo",
        "description": "x",
        "version": "1.0.0",
        "count": 3,
        "flag": True,
        "list": ["a", "b"],
    }


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("# no frontmatter\n", 'must begin with a "---" line'),
        ("---\nname: demo\n", "no closing"),
        ("---\n---\n", "empty"),
        ("---\n- a\n- b\n---\n", "mapping"),
        ("---\nname: demo\ndescription: 2026-12-06\n---\n", "not JSON"),
        ("---\nname: demo\ndescription: x\nbroken: [\n---\n", "not valid YAML"),
        ("---\n123: x\nname: demo\n---\n", "not a string"),
        ("---\nname: demo\ndescription: x\nscore: .nan\n---\n", "not JSON"),
        ("---\nname: first\nname: second\ndescription: x\n---\n", "repeats the key"),
    ],
)
def test_refuses_frontmatter_that_cannot_be_published(text: str, message: str) -> None:
    with pytest.raises(FrontmatterError, match=message):
        parse_frontmatter(text)


def test_deeply_nested_frontmatter_is_refused_not_a_crash() -> None:
    text = "---\nname: " + "[" * 500 + "]" * 500 + "\ndescription: x\n---\n"
    with pytest.raises(FrontmatterError, match="not valid YAML"):
        parse_frontmatter(text)
