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

import copy
import hashlib
import logging
import os
import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any

from mcp_types import Resource

from v_mcp._vendor.shared_skills import (
    MAX_RESOURCES_PER_SKILL,
    MAX_TOTAL_SIZE,
    Skill,
    SkillResource,
)
from v_mcp.frontmatter import FrontmatterError, parse_frontmatter
from v_mcp.uri import MANIFEST, skill_uri

__all__ = [
    "DIRECTORY_MIME_TYPE",
    "Catalog",
    "CatalogError",
    "CatalogFile",
    "CatalogSkill",
    "load_catalog",
]

logger = logging.getLogger(__name__)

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
    _by_uri: Mapping[str, CatalogSkill]

    # -- lookups ---------------------------------------------------------

    def entries(self) -> list[Skill]:
        """The wire entries for `skills/list`, sorted by URI (deep copies)."""
        return [
            skill.entry.model_copy(deep=True)
            for skill in sorted(self.skills, key=lambda item: str(item.entry.uri))
        ]

    def skill(self, name: str) -> CatalogSkill | None:
        return self._by_name.get(name)

    def skill_by_uri(self, uri: str) -> CatalogSkill | None:
        return self._by_uri.get(uri)

    def file(self, uri: str) -> CatalogFile | None:
        return self._files.get(uri)

    def files(self) -> Mapping[str, CatalogFile]:
        return self._files

    def directory(self, uri: str) -> tuple[Resource, ...] | None:
        return self._directories.get(uri)

    # -- reads -----------------------------------------------------------

    def read_bytes(self, entry: CatalogFile) -> bytes:
        """Read a published file, refusing a file that changed since startup.

        The file is hashed in 64 KiB blocks. The read stops as soon as the
        total passes the published size, so a file replaced by a huge one is
        refused without materializing it in memory.
        """
        path = self.root / entry.skill / entry.path
        try:
            resolved = path.resolve(strict=True)
        except OSError as exc:
            raise CatalogError(f"{entry.path} cannot be read: {exc.strerror or exc}") from exc

        skill_root = (self.root / entry.skill).resolve()
        if not resolved.is_relative_to(skill_root):
            raise CatalogError(f"{entry.path} resolves outside its skill directory")

        hasher = hashlib.sha256()
        chunks: list[bytes] = []
        total = 0
        try:
            with resolved.open("rb") as handle:
                while True:
                    chunk = handle.read(65536)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > entry.size:
                        break
                    hasher.update(chunk)
                    chunks.append(chunk)
        except OSError as exc:
            raise CatalogError(f"{entry.path} cannot be read: {exc.strerror or exc}") from exc

        digest = "sha256:" + hasher.hexdigest()
        if total != entry.size or digest != entry.digest:
            now = f"now {total} bytes / {digest}" if total <= entry.size else f"now at least {total} bytes"
            raise CatalogError(
                f"{entry.path} changed since the catalog was loaded "
                f"(published {entry.size} bytes / {entry.digest}, {now}); restart the server"
            )
        return b"".join(chunks)

    def read(self, entry: CatalogFile) -> tuple[bytes, str | None]:
        """Read a published file once: `(bytes, text)`, `text` None when not UTF-8."""
        data = self.read_bytes(entry)
        return data, _decode(data)


def load_catalog(root: Path) -> Catalog:
    """Build the catalog for every `<name>/SKILL.md` under `root`."""
    root = Path(root)
    if not root.exists():
        raise CatalogError(f"skills directory not found: {root}")
    if not root.is_dir():
        raise CatalogError(f"skills directory is not a directory: {root}")

    try:
        root_entries = sorted(os.scandir(root), key=lambda entry: entry.name)
    except OSError as exc:
        raise CatalogError(f"cannot list skills directory {root}: {exc.strerror or exc}") from exc

    skill_dirs: list[Path] = []
    for scanned in root_entries:
        if scanned.is_symlink() and scanned.is_dir():
            logger.warning("skipping symlinked skill directory %s", scanned.name)
            continue
        if scanned.is_dir(follow_symlinks=False):
            skill_dirs.append(Path(scanned.path))

    skills: list[CatalogSkill] = []
    files: dict[str, CatalogFile] = {}
    directories: dict[str, tuple[Resource, ...]] = {}

    for skill_dir in skill_dirs:
        if skill_dir.name.startswith("."):
            continue
        if not (skill_dir / MANIFEST).is_file():
            logger.warning("skipping %s: no %s inside", skill_dir.name, MANIFEST)
            continue
        try:
            skill = _load_skill(root, skill_dir)
        except RecursionError as exc:
            raise CatalogError(f"{skill_dir}: skill is nested too deeply") from exc
        skills.append(skill)
        for entry in skill.files:
            if entry.uri in files:  # pragma: no cover - impossible with distinct roots
                raise CatalogError(f"duplicate resource URI {entry.uri}")
            files[entry.uri] = entry
        directories.update(_directory_index(skill))

    if not skills:
        raise CatalogError(f"no skills found under {root} (a skill is a folder holding {MANIFEST})")

    logger.info(
        "loaded catalog from %s: %d skills, %d files, %d bytes",
        root,
        len(skills),
        len(files),
        sum(entry.size for entry in files.values()),
    )
    return Catalog(
        root=root,
        skills=tuple(skills),
        _files=MappingProxyType(files),
        _directories=MappingProxyType(directories),
        _by_name=MappingProxyType({skill.name: skill for skill in skills}),
        _by_uri=MappingProxyType({skill.uri: skill for skill in skills}),
    )


def _load_skill(root: Path, directory: Path) -> CatalogSkill:
    name = directory.name
    if not _NAME_RE.fullmatch(name):
        raise CatalogError(f"{directory}: skill folder name must be lowercase letters, digits or hyphens")

    manifest = directory / MANIFEST
    if manifest.is_symlink():
        raise CatalogError(f"{manifest}: {MANIFEST} is a symlink; publish the file itself")

    # Size and count limits come from stat() before any file is read,
    # the manifest included, so an oversized skill is refused unread.
    paths = list(_walk(directory))
    if len(paths) > MAX_RESOURCES_PER_SKILL:
        raise CatalogError(f"{directory}: {len(paths)} files exceeds the {MAX_RESOURCES_PER_SKILL}-file limit")

    total = 0
    for path in paths:
        try:
            total += path.stat().st_size
        except OSError as exc:
            raise CatalogError(f"{path}: cannot be read: {exc.strerror or exc}") from exc
    if total > MAX_TOTAL_SIZE:
        raise CatalogError(f"{directory}: {total} bytes exceeds the {MAX_TOTAL_SIZE}-byte limit")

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
    for path in paths:
        relative = path.relative_to(directory).as_posix()
        try:
            data = path.read_bytes()
        except OSError as exc:
            raise CatalogError(f"{path}: cannot be read: {exc.strerror or exc}") from exc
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
        frontmatter=MappingProxyType(copy.deepcopy(dict(entry.frontmatter))),
        files=tuple(entries),
        entry=entry,
    )


def _walk(directory: Path) -> Iterator[Path]:
    """Yield regular files under `directory`, skipping dot names, symlinks and bytecode.

    `__pycache__` and `.pyc` files are skipped because an installed wheel
    compiled with `--compile-bytecode` would otherwise publish them as skill
    resources that the golden manifest never counted.
    """
    try:
        scanned = sorted(os.scandir(directory), key=lambda item: item.name)
    except OSError as exc:
        raise CatalogError(f"{directory}: cannot list directory: {exc.strerror or exc}") from exc
    for entry in scanned:
        if entry.name.startswith(".") or entry.name == "__pycache__":
            continue
        if entry.is_symlink():
            continue
        if entry.is_dir(follow_symlinks=False):
            yield from _walk(Path(entry.path))
        elif entry.is_file(follow_symlinks=False) and not entry.name.endswith(".pyc"):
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
