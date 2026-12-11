---
type: Architecture
title: Protocolo MCP e eras de handshake
description: Extensão io.modelcontextprotocol/skills, ferramentas de fallback, shim de handshake legado e pin de mcp==2.3.0.
tags: [architecture, mcp, protocol, extensions, vendor]
status: stable
generated: { by: "antigravity/agent", at: "2026-12-11T00:59:22Z" }
sources:
  - id: server-module
    resource: "vstack repo: src/v_mcp/server.py"
    title: Implementação das duas superfícies MCP e middleware de handshake
  - id: vendor-attribution
    resource: "vstack repo: src/v_mcp/_vendor/ATTRIBUTION.md"
    title: Justificativa e revisão dos módulos vendorizados do SDK
  - id: pyproject
    resource: "vstack repo: pyproject.toml"
    title: Pin de dependência mcp==2.3.0
  - id: python-sdk
    resource: https://github.com/modelcontextprotocol/python-sdk
    title: Repositório oficial do MCP Python SDK
---

# Protocolo MCP e eras de handshake

O servidor `v-mcp` expõe o mesmo catálogo por duas superfícies simultâneas em `src/v_mcp/server.py`: a extensão oficial `io.modelcontextprotocol/skills` (SEP-2640) e três ferramentas somente leitura de fallback.[^server-module]

## Superfície da extensão Skills

Quando o host negocia a extensão `io.modelcontextprotocol/skills`, o servidor declara `directoryRead: true` e atende quatro operações:[^server-module]

- `skills/list`: retorna todas as skills ordenadas por URI com frontmatter e manifesto de recursos (`uri`, `size`, `digest`).
- `skills/get`: retorna uma skill específica pelo URI `skill://<nome>/SKILL.md` ou `INVALID_PARAMS`.
- `resources/read`: lê qualquer arquivo publicado via recurso `skill://{+path}` validado pelo catálogo.
- `resources/directory/read`: lista os filhos diretos de uma pasta publicada (`inode/directory` e arquivos).

## Ferramentas de fallback

Hosts que enxergam apenas ferramentas recebem três tools marcadas com `read_only_hint=True` e `destructive_hint=False`:[^server-module]

| Ferramenta | Entrada | Saída JSON |
| :--- | :--- | :--- |
| `list_skills` | — | Lista com `name`, `description`, `uri` e contagem `files`. |
| `read_skill` | `name` | Conteúdo de `SKILL.md` e manifesto (`uri`, `size`, `digest`). |
| `read_skill_file` | `uri` | Conteúdo UTF-8 (ou base64), `skill` e `mimeType`. |

## As duas eras de protocolo e o shim legado

O SDK `mcp==2.3.0` remove `capabilities.extensions` da resposta do handshake legado `initialize` (`2025-11-25`), embora o cliente TypeScript padrão (`@modelcontextprotocol/client` e hosts atuais) use essa era por padrão.[^server-module]

Para manter `supported: true` nos dois modos, `build_server` registra o middleware `_advertise_legacy_extensions`, que injeta `capabilities.extensions["io.modelcontextprotocol/skills"] = {"directoryRead": True}` quando o método é `initialize`.[^server-module] Na era moderna (`server/discover`, `2026-07-28`), o próprio SDK já anuncia a extensão no fluxo padrão.[^server-module]

## Pin de `mcp==2.3.0` e módulos `_vendor/`

A dependência `mcp==2.3.0` é um pin rígido porque `src/v_mcp/_vendor/shared_skills.py` e `src/v_mcp/_vendor/server_skills.py` portam os módulos `src/mcp/shared/skills.py` e `src/mcp/server/skills.py` do `modelcontextprotocol/python-sdk` no commit `77001c96f9507be0f4d009b83210a384a5e08bda` (licença MIT).[^pyproject][^vendor-attribution][^python-sdk]

Apenas a linha de import em `server_skills.py` difere do upstream para apontar para `v_mcp._vendor.shared_skills`.[^vendor-attribution] O uso de FastMCP 4.2.7 foi descartado porque ele não declara a extensão no handshake, fazendo com que um `SkillsClient` independente reporte `supported: false`.[^vendor-attribution]

## Documentos relacionados

- Veja [Visão geral do v-mcp](./overview.md) e [Catálogo e integridade](./catalog-and-integrity.md) para o fluxo completo do processo.
- Consulte [Vendorização e atualizações](../operations/vendoring-and-updates.md) para o procedimento de atualização de `mcp==2.3.0`.
- Consulte [Verificação e testes](../operations/verification-and-testing.md) para os testes das duas eras em `tests/test_wire.py` e `harness/skills.test.mjs`.

[^server-module]: Implementação das duas superfícies MCP e middleware de handshake
[^vendor-attribution]: Justificativa e revisão dos módulos vendorizados do SDK
[^pyproject]: Pin de dependência mcp==2.3.0
[^python-sdk]: Repositório oficial do MCP Python SDK
