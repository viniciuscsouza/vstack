"""Build the `v-mcp` MCP server: the Skills extension plus tool-only fallbacks.

Two surfaces, one catalog:

* the `io.modelcontextprotocol/skills` extension (`skills/list`, `skills/get`,
  `resources/read`, `resources/directory/read`) for hosts that negotiate it;
* `list_skills`, `read_skill`, `read_skill_file` for hosts that only see tools.

Both read through `Catalog`, so they cannot disagree about what is published or
return bytes that do not match the digest they advertise.
"""

from __future__ import annotations

import base64
import json
import logging
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError
from mcp.shared.exceptions import MCPError
from mcp_types import ToolAnnotations
from mcp_types.jsonrpc import INTERNAL_ERROR, INVALID_PARAMS

from v_mcp import __version__
from v_mcp._vendor.server_skills import Skills
from v_mcp._vendor.shared_skills import (
    EXTENSION_ID,
    GetSkillParams,
    GetSkillResult,
    ListSkillsParams,
    ListSkillsResult,
    ReadDirectoryParams,
    ReadDirectoryResult,
)
from v_mcp.catalog import Catalog, CatalogError, CatalogFile, CatalogSkill, load_catalog

logger = logging.getLogger(__name__)

__all__ = ["INSTRUCTIONS", "build_server", "default_skills_dir", "resolve_skills_dir"]

INSTRUCTIONS = """\
Este servidor publica as skills do framework de engenharia vstack.

Descubra as skills com `skills/list` e leia cada arquivo com `resources/read`.
`resources/directory/read` lista o conteúdo de uma pasta de skill.
Em clientes que só expõem ferramentas, use `list_skills`, `read_skill` e
`read_skill_file` como fallback equivalente. Leia o `SKILL.md` inteiro antes de
seguir uma skill e trate os arquivos auxiliares como parte dela: os caminhos
relativos no texto resolvem contra a raiz da skill.

Nada aqui é executado no servidor. Scripts publicados por uma skill são
referência: copie para o projeto, revise e rode no ambiente do projeto."""

_SKILL_NOTES = {
    "hardmode": "Carregue `hardmode` antes de qualquer tarefa de engenharia: ela é o motor de processo.",
    "requirements": "`requirements` transforma pedido vago em spec verificável antes do código.",
    "software-design": "`software-design` registra decisão de arquitetura e ADR.",
    "frontend-design": "`frontend-design` cobre a superfície de UI.",
    "cli-design": "`cli-design` cobre a superfície de linha de comando.",
    "code-review": "`code-review` revisa o diff antes do merge.",
    "okf-open-knowledge-format": "`okf-open-knowledge-format` estrutura a wiki do projeto em OKF.",
    "setup": "`setup` cria ou atualiza o `AGENTS.md` do projeto sem perder as regras locais.",
    "auditoria-de-contexto": "`auditoria-de-contexto` audita texto voltado a agentes e poda o que a ablação não aprova.",
    "plano-alinhado": "`plano-alinhado` alinha o plano em propostas numeradas antes de codar, quando o usuário pede um lplan.",
}


def _instructions(catalog: Catalog) -> str:
    """Server instructions with the inventory taken from the loaded catalog."""
    notes = [_SKILL_NOTES[skill.name] for skill in catalog.skills if skill.name in _SKILL_NOTES]
    inventory = ", ".join(f"`{skill.name}`" for skill in catalog.skills)
    parts = [INSTRUCTIONS, "", f"Skills publicadas neste servidor: {inventory}."]
    if notes:
        parts.append(" ".join(notes))
    return "\n".join(parts)


def default_skills_dir() -> Path:
    """The skills shipped inside the installed package."""
    return Path(__file__).resolve().parent / "skills"


def resolve_skills_dir(explicit: Path | None = None) -> Path:
    """Pick the catalog root: explicit flag, then the package data."""
    return Path(explicit).expanduser().resolve() if explicit is not None else default_skills_dir()


async def _advertise_legacy_extensions(ctx: Any, call_next: Any) -> Any:
    """Put the Skills capability back on the 2025-11-25 handshake.

    `mcp` 2.3.0 sieves `capabilities.extensions` out of the legacy
    `InitializeResult`, while the released TypeScript client (Claude Code,
    VS Code, the official `SkillsClient`) defaults to 2025-11-25. Without this
    the extension is served in-process but invisible on the wire, so current
    hosts fall back to the three tools. The setting is idempotent: modern
    clients already get it from the SDK's own discover path.
    """
    result = await call_next(ctx)
    if ctx.method == "initialize" and isinstance(result, dict):
        capabilities = result.get("capabilities")
        if isinstance(capabilities, dict):
            extensions = capabilities.get("extensions")
            if not isinstance(extensions, dict):
                extensions = {}
                capabilities["extensions"] = extensions
            extensions[EXTENSION_ID] = {"directoryRead": True}
    return result


def build_server(skills_dir: Path | None = None, *, version: str = __version__) -> MCPServer:
    """Load the catalog and wire both surfaces onto one `MCPServer`."""
    catalog = load_catalog(resolve_skills_dir(skills_dir))

    mcp = MCPServer(
        "v-mcp",
        title="vstack",
        version=version,
        instructions=_instructions(catalog),
        middleware=[_advertise_legacy_extensions],
        extensions=[
            Skills(
                list_skills=_list_skills(catalog),
                get_skill=_get_skill(catalog),
                read_directory=_read_directory(catalog),
            )
        ],
    )

    @mcp.resource(
        "skill://{+path}",
        name="skill-file",
        title="Arquivo de skill",
        description="Um arquivo publicado por uma skill, pelo URI do manifesto.",
        mime_type="text/markdown",
    )
    def read_skill_resource(path: str) -> str | bytes:
        entry = _resource_file(catalog, "skill://" + path)
        data, text = _read_for_resource(catalog, entry)
        return text if text is not None else data

    @mcp.tool(
        name="list_skills",
        title="List skills",
        description=(
            "Lista as skills publicadas por este servidor: nome, descrição, URI do SKILL.md "
            "e quantos arquivos cada uma tem. Não lê conteúdo nem filtra; use read_skill para "
            "abrir uma skill pelo nome."
        ),
        annotations=ToolAnnotations(title="List skills", read_only_hint=True, destructive_hint=False),
        structured_output=False,
    )
    def list_skills() -> str:
        return _json(
            [
                {
                    "name": skill.name,
                    "description": skill.frontmatter.get("description", ""),
                    "uri": skill.uri,
                    "files": len(skill.files),
                }
                for skill in catalog.skills
            ]
        )

    @mcp.tool(
        name="read_skill",
        title="Read skill",
        description=(
            "Lê o SKILL.md inteiro de uma skill pelo nome exato de list_skills e devolve o "
            "manifesto dos arquivos (URI, tamanho e SHA-256). Recusa nome fora do catálogo. "
            "Não lê arquivos de apoio: use read_skill_file com o URI do manifesto."
        ),
        annotations=ToolAnnotations(title="Read skill", read_only_hint=True, destructive_hint=False),
        structured_output=False,
    )
    def read_skill(name: str) -> str:
        skill = catalog.skill(name)
        if skill is None:
            raise ToolError(f"skill não publicada por este servidor: {name!r}")
        data, text = _read_for_tool(catalog, _manifest(skill))
        return _json(
            {
                "name": skill.name,
                "description": skill.frontmatter.get("description", ""),
                "uri": skill.uri,
                "content": text if text is not None else base64.b64encode(data).decode("ascii"),
                "files": [{"uri": item.uri, "size": item.size, "digest": item.digest} for item in skill.files],
            }
        )

    @mcp.tool(
        name="read_skill_file",
        title="Read skill file",
        description=(
            "Lê um arquivo de apoio de uma skill pelo URI exato listado no manifesto de "
            "read_skill. Recusa URI fora do catálogo, com `..` ou de outro esquema. "
            "Não abre caminho arbitrário do sistema de arquivos e não executa o arquivo."
        ),
        annotations=ToolAnnotations(
            title="Read skill file", read_only_hint=True, destructive_hint=False
        ),
        structured_output=False,
    )
    def read_skill_file(uri: str) -> str:
        entry = _tool_file(catalog, uri)
        data, text = _read_for_tool(catalog, entry)
        payload: dict[str, Any] = {"uri": entry.uri, "skill": entry.skill, "mimeType": entry.mime_type}
        if text is None:
            payload["encoding"] = "base64"
            payload["content"] = base64.b64encode(data).decode("ascii")
        else:
            payload["content"] = text
        return _json(payload)

    return mcp


# -- extension handlers ---------------------------------------------------


def _list_skills(catalog: Catalog) -> Callable[..., Awaitable[ListSkillsResult]]:
    async def handler(ctx: Any, params: ListSkillsParams) -> ListSkillsResult:
        _reject_cursor(params.cursor)
        return ListSkillsResult(skills=catalog.entries())

    return handler


def _get_skill(catalog: Catalog) -> Callable[..., Awaitable[GetSkillResult]]:
    async def handler(ctx: Any, params: GetSkillParams) -> GetSkillResult:
        skill = catalog.skill_by_uri(params.uri)
        if skill is None:
            raise MCPError(code=INVALID_PARAMS, message=f"nenhuma skill publicada em {params.uri}")
        return GetSkillResult(skill=skill.entry)

    return handler


def _read_directory(catalog: Catalog) -> Callable[..., Awaitable[ReadDirectoryResult]]:
    async def handler(ctx: Any, params: ReadDirectoryParams) -> ReadDirectoryResult:
        _reject_cursor(params.cursor)
        children = catalog.directory(params.uri)
        if children is None:
            raise MCPError(code=INVALID_PARAMS, message=f"{params.uri} não é uma pasta publicada")
        return ReadDirectoryResult(resources=list(children))

    return handler


# -- helpers --------------------------------------------------------------


def _read_for_tool(catalog: Catalog, entry: CatalogFile) -> tuple[bytes, str | None]:
    """Read a file for a fallback tool, surfacing catalog failures as tool errors."""
    try:
        return catalog.read(entry)
    except CatalogError as exc:
        logger.error("refusing to serve %s: %s", entry.uri, exc)
        raise ToolError(str(exc)) from exc


def _read_for_resource(catalog: Catalog, entry: CatalogFile) -> tuple[bytes, str | None]:
    """Read a file for `resources/read`, surfacing catalog failures as MCP errors."""
    try:
        return catalog.read(entry)
    except CatalogError as exc:
        logger.error("refusing to serve %s: %s", entry.uri, exc)
        raise MCPError(code=INTERNAL_ERROR, message=str(exc)) from exc


def _manifest(skill: CatalogSkill) -> CatalogFile:
    return next(item for item in skill.files if item.path == "SKILL.md")


def _tool_file(catalog: Catalog, uri: str) -> CatalogFile:
    """Resolve a tool argument to a published file, or refuse with a tool error."""
    entry = catalog.file(uri)
    if entry is not None:
        return entry
    if catalog.directory(uri) is not None:
        raise ToolError(f"{uri} é uma pasta; peça um dos arquivos que o manifesto da skill lista")
    raise ToolError(f"{uri} não é um arquivo publicado por este servidor")


def _resource_file(catalog: Catalog, uri: str) -> CatalogFile:
    """Resolve a `resources/read` URI, or fail at the protocol level."""
    entry = catalog.file(uri)
    if entry is not None:
        return entry
    if catalog.directory(uri) is not None:
        raise MCPError(
            code=INVALID_PARAMS,
            message=f"{uri} é uma pasta; use resources/directory/read",
        )
    raise ResourceNotFoundError(uri)


def _reject_cursor(cursor: str | None) -> None:
    if cursor:
        raise MCPError(code=INVALID_PARAMS, message="este catálogo é servido em uma única página")


def _json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)
