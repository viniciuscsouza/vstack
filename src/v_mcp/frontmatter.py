"""Read the YAML frontmatter of a `SKILL.md`.

A skill file starts with a `---` line, the frontmatter mapping, a closing `---`
line, then the Markdown body. The frontmatter is published verbatim as JSON
inside the skill entry, so every value it produces has to be JSON-representable:
dates and other YAML-only scalars are rejected rather than silently coerced.
"""

from __future__ import annotations

import math
from typing import Any

import yaml

__all__ = ["FrontmatterError", "parse_frontmatter", "split_markdown"]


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
    body = body.removeprefix("\n")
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
    loader = yaml.SafeLoader(yaml_block)
    try:
        node = loader.get_single_node()
        if node is not None:
            _reject_duplicate_keys(node)
        parsed = loader.construct_document(node) if node is not None else None
    except FrontmatterError:
        raise
    except (yaml.YAMLError, RecursionError) as exc:
        raise FrontmatterError(f"frontmatter is not valid YAML: {exc}") from exc
    finally:
        loader.dispose()

    if parsed is None:
        raise FrontmatterError("frontmatter is empty")
    if not isinstance(parsed, dict):
        raise FrontmatterError("frontmatter must be a mapping of keys to values")

    problems: list[str] = []
    for key, value in parsed.items():
        if not isinstance(key, str):
            problems.append(f"key {key!r} is a {type(key).__name__}, not a string")
        elif not _is_json_safe(value):
            problems.append(f"{key!r} holds a {type(value).__name__}, which is not JSON")
    if problems:
        raise FrontmatterError("; ".join(problems))
    return parsed


def _reject_duplicate_keys(node: yaml.Node, seen_nodes: set[int] | None = None) -> None:
    """Refuse a repeated mapping key instead of letting the last value win.

    Merge keys (`<<`) are not chased: a key repeated through a merge is
    resolved by YAML semantics before construction and is not reported here.
    """
    if seen_nodes is None:
        seen_nodes = set()
    if id(node) in seen_nodes:
        return
    seen_nodes.add(id(node))
    if isinstance(node, yaml.MappingNode):
        seen: set[tuple[str, str]] = set()
        for key_node, value_node in node.value:
            if isinstance(key_node, yaml.ScalarNode):
                identity = (key_node.tag, key_node.value)
                if identity in seen:
                    raise FrontmatterError(f"frontmatter repeats the key {key_node.value!r}")
                seen.add(identity)
            _reject_duplicate_keys(key_node, seen_nodes)
            _reject_duplicate_keys(value_node, seen_nodes)
    elif isinstance(node, yaml.SequenceNode):
        for item in node.value:
            _reject_duplicate_keys(item, seen_nodes)


def _is_json_safe(value: object, depth: int = 0) -> bool:
    if depth > 100:
        return False
    if isinstance(value, float):
        return math.isfinite(value)
    if value is None or isinstance(value, str | int | bool):
        return True
    if isinstance(value, list):
        return all(_is_json_safe(item, depth + 1) for item in value)
    if isinstance(value, dict):
        return all(
            isinstance(key, str) and _is_json_safe(item, depth + 1) for key, item in value.items()
        )
    return False
