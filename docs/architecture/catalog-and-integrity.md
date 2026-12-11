---
type: Architecture
title: Catálogo e integridade
description: Carregamento imutável no startup, validação de frontmatter YAML/JSON, codificação skill:// e verificação SHA-256 por leitura.
tags: [architecture, catalog, integrity, frontmatter, uri]
status: stable
generated: { by: "antigravity/agent", at: "2026-12-11T01:22:16Z" }
sources:
  - id: catalog-module
    resource: "vstack repo: src/v_mcp/catalog.py"
    title: Carregador imutável de catálogo e verificação de digest
  - id: frontmatter-module
    resource: "vstack repo: src/v_mcp/frontmatter.py"
    title: Parser estrito de frontmatter YAML para JSON
  - id: uri-module
    resource: "vstack repo: src/v_mcp/uri.py"
    title: Construção e percent-encoding de URIs skill://
  - id: server-module
    resource: "vstack repo: src/v_mcp/server.py"
    title: Resolução segura de recursos e recusa de pastas ou caminhos fora do catálogo
---

# Catálogo e integridade

O módulo `src/v_mcp/catalog.py` constrói um `Catalog` imutável uma única vez no startup via `load_catalog(root)`.[^catalog-module] Isso impede que um host receba uma skill parcialmente atualizada durante a sessão.

## Descoberta de skills e limites estruturais

- Cada pasta direta sob a raiz que não começa com `.` e contém `SKILL.md` vira uma `CatalogSkill`.[^catalog-module]
- O nome da pasta precisa casar com `^[a-z0-9]+(?:-[a-z0-9]+)*$` e ser idêntico ao campo `name` do frontmatter.[^catalog-module]
- O campo `description` precisa ser uma string não vazia.[^catalog-module]
- `_walk` ignora entradas com nome iniciado por `.`, symlinks, diretórios `__pycache__` e arquivos `.pyc`, para que um wheel instalado com `--compile-bytecode` não publique bytecode como recurso de skill.[^catalog-module]
- Cada skill respeita os limites `MAX_RESOURCES_PER_SKILL` e `MAX_TOTAL_SIZE` importados de `v_mcp._vendor.shared_skills`. Os limites são conferidos por `stat()` sobre os arquivos em disco antes de qualquer leitura, incluído o `SKILL.md`.[^catalog-module]
- Pastas vazias ou diretórios inexistentes levantam `CatalogError`.[^catalog-module]

## Regras de frontmatter

`src/v_mcp/frontmatter.py` exige abertura e fechamento com `---`, parseia uma única vez com `yaml.SafeLoader` e rejeita qualquer valor que não seja representável diretamente em JSON (`None`, `str`, `int`, `float` finito, `bool`, `list` e `dict` com chaves `str` no topo e nos aninhados).[^frontmatter-module] Chave de topo não-string, `float` NaN ou infinito, chave duplicada no mesmo mapping e aninhamento além do limite de profundidade (incluído o `RecursionError` do parser) viram `FrontmatterError`, não exceção crua nem valor silenciosamente convertido.[^frontmatter-module] Datas YAML não cotadas são recusadas em vez de convertidas silenciosamente, porque o frontmatter é publicado literal como JSON na entrada da skill.[^frontmatter-module]

## URIs `skill://` e índice de diretórios

`src/v_mcp/uri.py` gera URIs no formato `skill://<nome>/<part>/...`.[^uri-module] A função `encode_segment` preserva apenas o conjunto seguro `!$&'()*+,.:;=@[]|~-` e converte `.` e `..` em `%2E` e `%2E%2E`.[^uri-module]

Para cada pasta interna da skill, `_directory_index` pré-calcula os filhos diretos em ordem lexicográfica de URI, atribuindo `inode/directory` às subpastas.[^catalog-module]

## Verificação de bytes e contenção de caminho

Em toda leitura (`Catalog.read_bytes`), o servidor:[^catalog-module]

1. Resolve o caminho real com `path.resolve(strict=True)` e exige `resolved.is_relative_to(skill_root)`.
2. Relê os bytes do disco em blocos de 64 KiB, parando assim que o total passa o tamanho publicado, e calcula `sha256:<hex>` incremental.
3. Compara com `entry.size` e `entry.digest` publicados no startup; qualquer divergência levanta `CatalogError` exigindo reinício do servidor.

Nas rotas MCP (`resources/read` e `read_skill_file`), caminhos de pasta, URIs fora do catálogo, `..` ou esquemas diferentes de `skill://` são recusados explicitamente.[^server-module] Um `CatalogError` de leitura vira `ToolError` nas ferramentas de fallback e `MCPError` de erro interno (`-32603`) em `resources/read`, com mensagem sem caminho absoluto; o erro original vai para o log em stderr.[^server-module]

## Documentos relacionados

- Veja [Visão geral do v-mcp](./overview.md) e [Protocolo MCP e eras de handshake](./protocol-and-eras.md) para o restante da arquitetura.
- Veja [Skills publicadas](../catalog/published-skills.md) para a lista de skills atualmente no catálogo.

[^catalog-module]: Carregador imutável de catálogo e verificação de digest
[^frontmatter-module]: Parser estrito de frontmatter YAML para JSON
[^uri-module]: Construção e percent-encoding de URIs skill://
[^server-module]: Resolução segura de recursos e recusa de pastas ou caminhos fora do catálogo
