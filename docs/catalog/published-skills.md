---
type: Reference
title: Skills publicadas em src/v_mcp/skills/
description: Inventário das skills servidas pelo v-mcp, licenças, proveniência e contrato do template setup.
tags: [catalog, skills, vendoring, licenses, setup]
status: stable
generated: { by: "antigravity/agent", at: "2026-12-11T01:22:16Z" }
sources:
  - id: vendor-doc
    resource: "vstack repo: VENDOR.md"
    title: Proveniência, commits e alterações locais das skills vendorizadas
  - id: golden-manifest
    resource: "vstack repo: tests/fixtures/skills-manifest.json"
    title: Manifesto dourado de preservação byte a byte
  - id: setup-template
    resource: "vstack repo: src/v_mcp/skills/setup/templates/AGENTS.md"
    title: Template gerenciado do AGENTS.md para projetos consumidores
  - id: pstack-repo
    resource: https://github.com/viniciuscsouza/pstack
    title: Origem da skill hardmode
  - id: fabricio-skills
    resource: https://github.com/fabricioctelles/skills
    title: Origem da skill okf-open-knowledge-format
  - id: skills-lock
    resource: "vstack repo: skills-lock.json"
    title: Registro de importação do lplan com commit travado
---

# Skills publicadas em `src/v_mcp/skills/`

O diretório `src/v_mcp/skills/` contém atualmente **10 pastas de skills** e **117 arquivos** em disco.

## Inventário atual em disco

| Skill | Arquivos | Origem / Licença | Observações |
| :--- | --: | :--- | :--- |
| `auditoria-de-contexto` | 1 | Local / MIT | Wrapper fino sobre `hardmode/workflows/no-prose.md`, com as salvaguardas dele explícitas. |
| `cli-design` | 3 | Local / MIT | Design de linha de comando. |
| `code-review` | 3 | Local / MIT | Revisão de diff e PR por risco. |
| `frontend-design` | 3 | Local / MIT | Design de interface de produto. |
| `hardmode` | 90 | `viniciuscsouza/pstack` / MIT | Cópia fiel do commit `3909c029b4b11eaa0f68da5ec4d24c9c666a3e67`.[^vendor-doc][^pstack-repo] |
| `okf-open-knowledge-format` | 7 | `fabricioctelles/skills` / Apache-2.0 | Cópia do commit `de8a12dcdd657e2c36eeea2c090c03d101055acb` com frontmatter achatado.[^vendor-doc][^fabricio-skills] |
| `plano-alinhado` | 2 | `lucasmeijer/lucas-skills` / MIT | Adaptação do `lplan` upstream no commit travado em `skills-lock.json`, republicada sob MIT por declaração do mantenedor em 2026-12-11.[^vendor-doc][^skills-lock] |
| `requirements` | 3 | Local / MIT | Especificação verificável antes do código. |
| `setup` | 2 | Local / MIT | Publica o template de `AGENTS.md` para projetos consumidores.[^vendor-doc] |
| `software-design` | 3 | Local / MIT | Decisões de arquitetura e ADRs. |

## Estado de sincronia com testes e manifesto

`tests/fixtures/skills-manifest.json` registra 117 arquivos e é a fonte única das contagens: os testes Python e o harness derivam dele por skill, em vez de repetir literais em seis lugares.[^golden-manifest] A suíte passou com 75 testes após a ressincronização. A skill `plano-alinhado` foi republicada sob MIT depois de uma remoção temporária enquanto a licença de origem estava pendente; o registro completo está em `VENDOR.md`.[^vendor-doc]

## Proveniência e licenças

- **`hardmode`**: cópia sem alterações locais do `pstack`; validada por `src/v_mcp/skills/hardmode/scripts/validate-hardmode.sh`.[^vendor-doc]
- **`okf-open-knowledge-format`**: texto da licença Apache-2.0 em `LICENSES/Apache-2.0.txt` (incluído no wheel via `pyproject.toml`).[^vendor-doc] No `SKILL.md`, `metadata.date` foi convertido para string e `metadata.upstream` foi achatado em `upstream_repo`, `upstream_commit` e `upstream_previous` para cumprir a regra de strings no `metadata`.[^vendor-doc]

## Contrato da skill `setup`

O arquivo `src/v_mcp/skills/setup/templates/AGENTS.md` é o modelo entregue aos projetos consumidores.[^setup-template] Ele precisa:[^vendor-doc][^setup-template]

- citar `vstack:hardmode` e `vstack:okf-open-knowledge-format`;
- cercar o bloco gerenciado com `<!-- vstack:start -->` e `<!-- vstack:end -->`;
- evitar caminhos absolutos específicos de ambiente local.

## Documentos relacionados

- Veja [Skills locais em .agents/skills/](./local-agent-skills.md) para as skills de uso interno dos agentes neste repositório.
- Veja [Catálogo e integridade](../architecture/catalog-and-integrity.md) e [Vendorização e atualizações](../operations/vendoring-and-updates.md).

[^vendor-doc]: Proveniência, commits e alterações locais das skills vendorizadas
[^golden-manifest]: Manifesto dourado de preservação byte a byte
[^setup-template]: Template gerenciado do AGENTS.md para projetos consumidores
[^pstack-repo]: Origem da skill hardmode
[^fabricio-skills]: Origem da skill okf-open-knowledge-format
[^skills-lock]: Registro de importação do lplan com commit travado
