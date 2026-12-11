---
type: Reference
title: Skills locais em .agents/skills/
description: Skills de trabalho usadas por agentes dentro do repositório vstack e rastreamento em skills-lock.json.
tags: [catalog, agents, skills, workflow, okf]
status: stable
generated: { by: "antigravity/agent", at: "2026-12-11T01:22:16Z" }
sources:
  - id: root-agents
    resource: "vstack repo: AGENTS.md"
    title: Regras raiz e roteamento das skills locais
  - id: skills-lock
    resource: "vstack repo: skills-lock.json"
    title: Lockfile de origem das skills instaladas
  - id: hardmode-local
    resource: "vstack repo: .agents/skills/hardmode/SKILL.md"
    title: Definição local da skill hardmode
  - id: okf-local
    resource: "vstack repo: .agents/skills/okf-open-knowledge-format/SKILL.md"
    title: Definição local da skill okf-open-knowledge-format
  - id: plano-local
    resource: "vstack repo: .agents/skills/plano-alinhado/SKILL.md"
    title: Definição local da skill plano-alinhado
  - id: auditoria-local
    resource: "vstack repo: .agents/skills/auditoria-de-contexto/SKILL.md"
    title: Definição local da skill auditoria-de-contexto
---

# Skills locais em `.agents/skills/`

As pastas em `.agents/skills/` orientam os agentes que operam **neste repositório**. Elas ficam separadas de `src/v_mcp/skills/`, que é o catálogo empacotado e servido pelo binário `v-mcp`.[^root-agents]

## Skills disponíveis

| Skill | Arquivos | Quando acionar |
| :--- | --: | :--- |
| `hardmode` | 90 | Em toda tarefa de engenharia: playbooks, checklist, princípios e workflows de escrita (`technical-writing.md`, `prose-cleanup.md`) e verificação.[^root-agents][^hardmode-local] |
| `okf-open-knowledge-format` | 7 | Ao consultar, criar, enriquecer ou validar o knowledge base OKF v0.3 em `docs/`.[^root-agents][^okf-local] |
| `plano-alinhado` | 2 | Quando o usuário solicitar `lplan`, plano por propostas numeradas ou alinhamento prévio antes de editar código.[^root-agents][^plano-local] |
| `auditoria-de-contexto` | 1 | Para auditar prosa voltada a agentes, substituir regras verificáveis por checks automáticos e podar por ablação.[^root-agents][^auditoria-local] |

As quatro skills locais (`hardmode`, `okf-open-knowledge-format`, `plano-alinhado`, `auditoria-de-contexto`) têm conteúdo idêntico às homônimas publicadas, garantido por `tests/test_local_skills_sync.py`.

## Rastreamento em `skills-lock.json`

O arquivo `skills-lock.json` na raiz (versão `2`) é o registro histórico das importações originais: `hardmode` (origem `viniciuscsouza/vstack`, caminho `src/v_mcp/skills/hardmode/SKILL.md`) e `lplan` (origem `lucasmeijer/lucas-skills`, caminho `skills/lplan/SKILL.md`).[^skills-lock] Ele não rastreia a sincronia corrente entre `.agents/skills/` e `src/v_mcp/skills/`; quem cobra isso é o teste de igualdade acima. Não há procedimento de regeneração do lock documentado porque o lock não é atualizado pelas skills locais compartilhadas.

## Documentos relacionados

- Veja [Skills publicadas em src/v_mcp/skills/](./published-skills.md) para o catálogo distribuído pelo servidor MCP.
- Veja [Verificação e testes](../operations/verification-and-testing.md) para validar o knowledge base com o script de `okf-open-knowledge-format`.

[^root-agents]: Regras raiz e roteamento das skills locais
[^skills-lock]: Lockfile de origem das skills instaladas
[^hardmode-local]: Definição local da skill hardmode
[^okf-local]: Definição local da skill okf-open-knowledge-format
[^plano-local]: Definição local da skill plano-alinhado
[^auditoria-local]: Definição local da skill auditoria-de-contexto
