"""Load the vendored skills into an immutable catalog.

The catalog is the single source of truth for everything the server publishes:
the `skills/list` entries, the per-file manifest (URI, size, SHA-256), the
directory listings and the bytes served by `resources/read` and by the fallback
tools. It is built once at startup and never re-read structurally, so a host
caching a manifest cannot be surprised by a half-updated skill in the middle of
a session. File *contents* are re-read on every request and checked against the
published digest, which catches an edit that lands after startup.
"""

from __future__ import annotations

import hashlib
import os
import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any

from mcp_types import Resource

from v_mcp._vendor.shared_skills import MAX_RESOURCES_PER_SKILL, MAX_TOTAL_SIZE, Skill, SkillResource
from v_mcp.frontmatter import FrontmatterError, parse_frontmatter
from v_mcp.uri import MANIFEST, skill_uri

__all__ = [
    "Catalog",
    "CatalogError",
    "CatalogFile",
    "CatalogSkill",
    "DIRECTORY_MIME_TYPE",
    "load_catalog",
]

DIRECTORY_MIME_TYPE = "inode/directory"

_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# Extension -> MIME type, mirroring the reference implementation.
_BY_EXTENSION = {
    "md": "text/markdown",
    "markdown": "text/markdown",
    "txt": "text/plain",
    "json": "application/json",
    "yaml": "application/yaml",
    "yml": "application/yaml",
    "py": "text/x-python",
    "sh": "application/x-sh",
    "bash": "application/x-sh",
    "js": "text/javascript",
    "mjs": "text/javascript",
    "ts": "text/typescript",
    "html": "text/html",
    "css": "text/css",
    "csv": "text/csv",
    "xml": "application/xml",
    "svg": "image/svg+xml",
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "gif": "image/gif",
    "webp": "image/webp",
    "pdf": "application/pdf",
}


class CatalogError(RuntimeError):
    """The skills directory cannot be served as a catalog."""


@dataclass(frozen=True, slots=True)
class CatalogFile:
    """One file of one skill, as published in the manifest."""

    skill: str
    path: str
    uri: str
    size: int
    digest: str
    mime_type: str
    is_text: bool


@dataclass(frozen=True, slots=True)
class CatalogSkill:
    """One skill: its root, its entry on the wire and its files."""

    name: str
    root: Path
    uri: str
    frontmatter: Mapping[str, Any]
    files: tuple[CatalogFile, ...]
    entry: Skill


@dataclass(frozen=True, slots=True)
class Catalog:
    """Every skill served by this process."""

    root: Path
    skills: tuple[CatalogSkill, ...]
    _files: Mapping[str, CatalogFile]
    _directories: Mapping[str, tuple[Resource, ...]]
    _by_name: Mapping[str, CatalogSkill]

    # -- lookups ---------------------------------------------------------

    def entries(self) -> list[Skill]:
        """The wire entries for `skills/list`, sorted by URI."""
        return [skill.entry for skill in self.skills]

    def skill(self, name: str) -> CatalogSkill | None:
        return self._by_name.get(name)

    def file(self, uri: str) -> CatalogFile | None:
        return self._files.get(uri)

    def files(self) -> Mapping[str, CatalogFile]:
        return self._files

    def directory(self, uri: str) -> tuple[Resource, ...] | None:
        return self._directories.get(uri)

    # -- reads -----------------------------------------------------------

    def read_bytes(self, entry: CatalogFile) -> bytes:
        """Read a published file, refusing a file that changed since startup."""
        path = self.root / entry.skill / entry.path
        try:
            resolved = path.resolve(strict=True)
        except OSError as exc:
            raise CatalogError(f"{entry.path} cannot be read: {exc}") from exc

        skill_root = (self.root / entry.skill).resolve()
        if not resolved.is_relative_to(skill_root):
            raise CatalogError(f"{entry.path} resolves outside {skill_root}")

        data = resolved.read_bytes()
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        if len(data) != entry.size or digest != entry.digest:
            raise CatalogError(
                f"{entry.path} changed since the catalog was loaded "
                f"(published {entry.size} bytes / {entry.digest}, now "
                f"{len(data)} bytes / {digest}); restart the server"
            )
        return data

    def read(self, entry: CatalogFile) -> tuple[bytes, str | None]:
        """Read a published file once: `(bytes, text)`, `text` None when not UTF-8."""
        data = self.read_bytes(entry)
        try:
            return data, data.decode("utf-8")
        except UnicodeDecodeError:
            return data, None

    def read_text(self, entry: CatalogFile) -> str | None:
        """Read a published file as UTF-8 text, or `None` when it is binary."""
        return self.read(entry)[1]


def load_catalog(root: Path) -> Catalog:
    """Build the catalog for every `<name>/SKILL.md` under `root`."""
    root = Path(root)
    if not root.is_dir():
        raise CatalogError(f"skills directory not found: {root}")

    skill_dirs = sorted(
        (Path(entry.path) for entry in os.scandir(root) if entry.is_dir(follow_symlinks=False)),
        key=lambda path: path.name,
    )

    skills: list[CatalogSkill] = []
    files: dict[str, CatalogFile] = {}
    directories: dict[str, tuple[Resource, ...]] = {}

    for skill_dir in skill_dirs:
        if skill_dir.name.startswith("."):
            continue
        if not (skill_dir / MANIFEST).is_file():
            continue
        skill = _load_skill(root, skill_dir)
        skills.append(skill)
        for entry in skill.files:
            if entry.uri in files:  # pragma: no cover - impossible with distinct roots
                raise CatalogError(f"duplicate resource URI {entry.uri}")
            files[entry.uri] = entry
        directories.update(_directory_index(skill))

    if not skills:
        raise CatalogError(f"no skills found under {root} (a skill is a folder holding {MANIFEST})")

    return Catalog(
        root=root,
        skills=tuple(skills),
        _files=MappingProxyType(files),
        _directories=MappingProxyType(directories),
        _by_name=MappingProxyType({skill.name: skill for skill in skills}),
    )


def _load_skill(root: Path, directory: Path) -> CatalogSkill:
    name = directory.name
    if not _NAME_RE.fullmatch(name):
        raise CatalogError(f"{directory}: skill folder name must be 1-64 lowercase letters, digits or hyphens")

    manifest = directory / MANIFEST
    try:
        text = manifest.read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(text)
    except (OSError, UnicodeDecodeError) as exc:
        raise CatalogError(f"{manifest}: cannot be read: {exc}") from exc
    except FrontmatterError as exc:
        raise CatalogError(f"{manifest}: {exc}") from exc

    published_name = frontmatter.get("name")
    if published_name != name:
        raise CatalogError(f"{manifest}: frontmatter name {published_name!r} must equal the folder name {name!r}")
    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip():
        raise CatalogError(f"{manifest}: frontmatter needs a non-empty description")

    entries: list[CatalogFile] = []
    for path in _walk(directory):
        relative = path.relative_to(directory).as_posix()
        data = path.read_bytes()
        entries.append(
            CatalogFile(
                skill=name,
                path=relative,
                uri=skill_uri(name, *relative.split("/")),
                size=len(data),
                digest="sha256:" + hashlib.sha256(data).hexdigest(),
                mime_type=_mime_type(path.name),
                is_text=_decode(data) is not None,
            )
        )

    entries.sort(key=lambda entry: entry.uri)
    if len(entries) > MAX_RESOURCES_PER_SKILL:
        raise CatalogError(f"{directory}: {len(entries)} files exceeds the {MAX_RESOURCES_PER_SKILL}-file limit")
    total = sum(entry.size for entry in entries)
    if total > MAX_TOTAL_SIZE:
        raise CatalogError(f"{directory}: {total} bytes exceeds the {MAX_TOTAL_SIZE}-byte limit")

    manifest_uri = skill_uri(name, MANIFEST)
    try:
        entry = Skill(
            uri=manifest_uri,
            frontmatter=dict(frontmatter),
            resources=[SkillResource(uri=item.uri, digest=item.digest, size=item.size) for item in entries],
        )
    except ValueError as exc:
        raise CatalogError(f"{manifest}: not a conformant skill entry: {exc}") from exc

    return CatalogSkill(
        name=name,
        root=directory,
        uri=manifest_uri,
        frontmatter=entry.frontmatter,
        files=tuple(entries),
        entry=entry,
    )


def _walk(directory: Path) -> Iterator[Path]:
    """Yield every regular file under `directory`, skipping dot names and symlinks."""
    for entry in sorted(os.scandir(directory), key=lambda item: item.name):
        if entry.name.startswith("."):
            continue
        if entry.is_symlink():
            continue
        if entry.is_dir(follow_symlinks=False):
            yield from _walk(Path(entry.path))
        elif entry.is_file(follow_symlinks=False):
            yield Path(entry.path)


def _directory_index(skill: CatalogSkill) -> dict[str, tuple[Resource, ...]]:
    """Map every directory URI of one skill to its direct children."""
    files_by_dir: dict[str, list[CatalogFile]] = {}
    dir_paths: set[str] = {""}
    for entry in skill.files:
        parts = entry.path.split("/")
        for depth in range(1, len(parts)):
            dir_paths.add("/".join(parts[:depth]))
        files_by_dir.setdefault("/".join(parts[:-1]), []).append(entry)

    index: dict[str, tuple[Resource, ...]] = {}
    for dir_path in dir_paths:
        prefix = f"{dir_path}/" if dir_path else ""
        children = [
            Resource(uri=entry.uri, name=entry.path.rsplit("/", 1)[-1], mime_type=entry.mime_type, size=entry.size)
            for entry in files_by_dir.get(dir_path, [])
        ]
        for sub in dir_paths:
            if sub and sub != dir_path and sub.startswith(prefix) and "/" not in sub[len(prefix) :]:
                children.append(
                    Resource(
                        uri=skill_uri(skill.name, *sub.split("/")),
                        name=sub.rsplit("/", 1)[-1],
                        mime_type=DIRECTORY_MIME_TYPE,
                    )
                )
        directory_uri = skill_uri(skill.name, *dir_path.split("/")) if dir_path else skill_uri(skill.name)
        index[directory_uri] = tuple(sorted(children, key=lambda item: str(item.uri)))
    return index


def _mime_type(file_name: str) -> str:
    _, dot, extension = file_name.rpartition(".")
    if not dot or not extension:
        return "application/octet-stream"
    return _BY_EXTENSION.get(extension.lower(), "application/octet-stream")


def _decode(data: bytes) -> str | None:
    """UTF-8 text of `data`, or `None` when it is not valid UTF-8."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None
