"""`skill://` URI construction, mirroring SEP-2640's resource mapping.

A skill lives at `skill://<name>/<path inside the skill>`. Every path segment is
percent-encoded the way the reference implementation does it, so a name with a
space or an `&` produces one canonical URI on both sides of the wire.
"""

from __future__ import annotations

from urllib.parse import quote

__all__ = ["MANIFEST", "SCHEME", "encode_segment", "skill_uri"]

SCHEME = "skill://"
MANIFEST = "SKILL.md"

# Characters kept literal inside a segment (the reference encoder's safe set).
_SAFE = "!$&'()*+,.:;=@[]|~-"


def encode_segment(segment: str) -> str:
    """Percent-encode one path segment, including the dots of `.` and `..`."""
    if segment in (".", ".."):
        return segment.replace(".", "%2E")
    return quote(segment, safe=_SAFE)


def skill_uri(name: str, *parts: str) -> str:
    """Build `skill://<name>/<part>/...` with each segment encoded."""
    segments = [encode_segment(name), *(encode_segment(part) for part in parts)]
    return SCHEME + "/".join(segments)
