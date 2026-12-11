---
type: Playbook
title: Verificação e testes
description: Comandos de verificação da superfície real para pytest, harness TypeScript, wheel, hardmode e bundle OKF.
tags: [operations, testing, verification, harness, okf]
status: stable
generated: { by: "antigravity/agent", at: "2026-12-11T01:18:23Z" }
sources:
  - id: root-agents
    resource: "vstack repo: AGENTS.md"
    title: Comandos de verificação definidos no repositório
  - id: readme
    resource: "vstack repo: README.md"
    title: Documentação de verificação e prova de interoperabilidade
  - id: ts-harness
    resource: "vstack repo: harness/skills.test.mjs"
    title: Suíte oficial com SkillsClient em TypeScript
  - id: wheel-inspector
    resource: "vstack repo: scripts/inspect_wheel.py"
    title: Auditoria do conteúdo empacotado no wheel
---

# Verificação e testes

Cada alteração no projeto deve ser comprovada na superfície correspondente.[^root-agents][^readme]

## 1. Suíte Python (unidade, fio stdio e preservação)

```bash
uv run pytest
```

Valida parsing de frontmatter, codificação de URI `skill://`, carga do catálogo, interface CLI (incluindo ausência de `--host` e `--port`), comunicação JSON-RPC real por subprocesso stdio nas duas eras e integridade byte a byte contra `tests/fixtures/skills-manifest.json`.[^readme]

## 2. Harness TypeScript oficial

```bash
(cd harness && npm install && npm test)
```

Executa `@modelcontextprotocol/client` (`SkillsClient`) contra o binário Python por stdio nas eras moderna (`2026-07-28`, via `server/discover`) e legada (`initialize`), conferindo `supported: true`, `directoryRead: true`, leituras verificadas por SHA-256, fallback tools e recusa de caminhos fora do catálogo.[^readme][^ts-harness]

## 3. Validadores de skills e knowledge base

```bash
# Integridade estrutural da skill hardmode
bash src/v_mcp/skills/hardmode/scripts/validate-hardmode.sh

# Conformidade OKF v0.3 do knowledge base em docs/
bash .agents/skills/okf-open-knowledge-format/scripts/validate.sh docs
```

O validador de OKF deve encerrar com código `0`, zero erros (`E3`) e confirmar `Bundle is OKF v0.3 conformant`.[^root-agents]

## 4. Auditoria de empacotamento (wheel)

```bash
uv build
uv run python scripts/inspect_wheel.py dist/v_mcp-*.whl
```

Lista tudo o que entra no pacote distribuído e confirma ausência de módulos TypeScript/JavaScript fora de `skills/` e ausência de módulos HTTP (`starlette`, `uvicorn`, `sse`). O inspetor sai com código 1 quando encontra algum desses módulos, então o passo reprova o build em vez de só informar.[^readme][^wheel-inspector]

O harness também roda contra o wheel instalado, que é o artefato que o usuário recebe:

```bash
uv venv /tmp/wheel-venv --python 3.12
uv pip install --python /tmp/wheel-venv/bin/python dist/v_mcp-*.whl
(cd harness && V_MCP_BIN=/tmp/wheel-venv/bin/v-mcp npm test)
```

## 5. Lint, tipos e CI

```bash
uv run ruff check src/v_mcp tests scripts
uv run mypy src/v_mcp tests scripts
```

Ruff e mypy têm escopo explícito no `pyproject.toml`: os diretórios vendorizados (`src/v_mcp/_vendor/` e `src/v_mcp/skills/`) ficam fora, porque são cópias byte a byte de terceiros. O workflow em `.github/workflows/ci.yml` roda estes comandos, o pytest em Python 3.12/3.13, os testes do `watch_pr` vendorizado em job separado, e o harness contra o wheel instalado.

## Documentos relacionados

- Veja [Vendorização e atualizações](./vendoring-and-updates.md) para os passos de regeneração de manifesto e re-vendorização.
- Veja [Protocolo MCP e eras de handshake](../architecture/protocol-and-eras.md) e [Skills publicadas](../catalog/published-skills.md).

[^root-agents]: Comandos de verificação definidos no repositório
[^readme]: Documentação de verificação e prova de interoperabilidade
[^ts-harness]: Suíte oficial com SkillsClient em TypeScript
[^wheel-inspector]: Auditoria do conteúdo empacotado no wheel
