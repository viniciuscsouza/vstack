"""Read the YAML frontmatter of a `SKILL.md`.

A skill file starts with a `---` line, the frontmatter mapping, a closing `---`
line, then the Markdown body. The frontmatter is published verbatim as JSON
inside the skill entry, so every value it produces has to be JSON-representable:
dates and other YAML-only scalars are rejected rather than silently coerced.
"""

from __future__ import annotations

from typing import Any

import yaml

__all__ = ["FrontmatterError", "split_markdown", "parse_frontmatter"]


class FrontmatterError(ValueError):
    """`SKILL.md` does not have a readable frontmatter block."""


def split_markdown(text: str) -> tuple[str, str]:
    """Split a `SKILL.md` into `(yaml_block, body)`."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise FrontmatterError('SKILL.md must begin with a "---" line')

    rest = text[4:]
    close = _find_closing_line(rest)
    if close is None:
        raise FrontmatterError('frontmatter has no closing "---" line')

    index, width = close
    body = rest[index + width :]
    if body.startswith("\n"):
        body = body[1:]
    return rest[:index], body


def _find_closing_line(rest: str) -> tuple[int, int] | None:
    offset = 0
    for line in rest.split("\n"):
        if line.rstrip(" \t") == "---":
            return offset, len(line)
        offset += len(line) + 1
    return None


def parse_frontmatter(text: str) -> dict[str, Any]:
    """Parse the frontmatter of a `SKILL.md` into JSON-safe values."""
    yaml_block, _ = split_markdown(text)
    try:
        parsed = yaml.safe_load(yaml_block)
    except yaml.YAMLError as exc:
        raise FrontmatterError(f"frontmatter is not valid YAML: {exc}") from exc

    if parsed is None:
        raise FrontmatterError("frontmatter is empty")
    if not isinstance(parsed, dict):
        raise FrontmatterError("frontmatter must be a mapping of keys to values")

    problems = [
        f"{key!r} holds a {type(value).__name__}, which is not JSON"
        for key, value in parsed.items()
        if not _is_json_safe(value)
    ]
    if problems:
        raise FrontmatterError("; ".join(problems))
    return parsed


def _is_json_safe(value: object) -> bool:
    if value is None or isinstance(value, str | int | float | bool):
        return True
    if isinstance(value, list):
        return all(_is_json_safe(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _is_json_safe(item) for key, item in value.items())
    return False
