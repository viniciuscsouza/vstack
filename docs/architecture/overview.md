---
type: Architecture
title: Visão geral do v-mcp
description: Estrutura de módulos, CLI stdio-only, precedência de diretório de skills e limites de fronteira.
tags: [architecture, cli, stdio, mcp, overview]
status: stable
generated: { by: "antigravity/agent", at: "2026-12-11T01:22:16Z" }
sources:
  - id: cli-module
    resource: "vstack repo: src/v_mcp/cli.py"
    title: Ponto de entrada CLI stdio-only
  - id: server-module
    resource: "vstack repo: src/v_mcp/server.py"
    title: Construção do servidor MCP e handlers
  - id: pyproject
    resource: "vstack repo: pyproject.toml"
    title: Metadados do pacote e dependências do v-mcp
---

# Visão geral do v-mcp

O `v-mcp` (versão `0.3.0`) é um servidor MCP local em Python 3.12 e 3.13 (`requires-python >=3.12,<3.14`) gerenciado por `uv` e empacotado com `hatchling`.[^pyproject] Ele publica skills de engenharia como dados somente leitura para hosts MCP conectados por `stdin`/`stdout`.[^cli-module]

## Ponto de entrada e precedência

O comando `v-mcp` executa `v_mcp.cli:main` e inicia `server.run("stdio")`.[^cli-module] A pasta raiz das skills é resolvida nesta ordem de precedência:[^cli-module][^server-module]

1. Flag `--skills-dir` na linha de comando.
2. Variável de ambiente `V_MCP_SKILLS_DIR`.
3. Diretório embutido no pacote em `src/v_mcp/skills/` (`default_skills_dir`).

Se o carregamento do catálogo falhar com `CatalogError`, o processo escreve o erro em `stderr` e encerra com código `1` sem escrever nada em `stdout`.[^cli-module]

## Mapa de módulos

| Módulo | Responsabilidade |
| :--- | :--- |
| `src/v_mcp/cli.py` | Parse de argumentos (`--skills-dir`, `--version`), resolução de origem e execução stdio. |
| `src/v_mcp/server.py` | Monta `MCPServer` único sobre um `Catalog`, registra extensão Skills e fallback tools. |
| `src/v_mcp/catalog.py` | Carrega skills no startup, calcula SHA-256, indexa pastas e valida bytes a cada leitura. |
| `src/v_mcp/frontmatter.py` | Separa e valida frontmatter YAML 1.2 como valores compatíveis com JSON. |
| `src/v_mcp/uri.py` | Constrói URIs `skill://<nome>/<caminho>` com percent-encoding por segmento. |
| `src/v_mcp/_vendor/` | Porta `shared_skills.py` e `server_skills.py` do SDK Python oficial. |

## Fronteiras do sistema

- **Somente stdio:** não existe transporte HTTP, SSE, `--host` ou `--port`. `stdout` carrega apenas o protocolo JSON-RPC.[^cli-module]
- **Sem execução no servidor:** os scripts dentro das skills são servidos como texto ou bytes; nenhuma ferramenta executa arquivos publicados.[^server-module]
- **Catálogo único:** a extensão MCP e as ferramentas de fallback leem do mesmo objeto `Catalog`, impedindo divergência de manifesto ou digest.[^server-module]

## Documentos relacionados

- Veja [Protocolo MCP e eras de handshake](./protocol-and-eras.md) para detalhes sobre a extensão `io.modelcontextprotocol/skills` e o pin de `mcp==2.3.0`.
- Veja [Catálogo e integridade](./catalog-and-integrity.md) para as regras de manifesto, URI e detecção de adulteração.
- Consulte [Skills publicadas](../catalog/published-skills.md) e [Verificação e testes](../operations/verification-and-testing.md) para inventário e comandos de checagem.

[^cli-module]: Ponto de entrada CLI stdio-only
[^server-module]: Construção do servidor MCP e handlers
[^pyproject]: Metadados do pacote e dependências do v-mcp
