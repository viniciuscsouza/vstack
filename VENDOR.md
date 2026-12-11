# Proveniência do material vendorizado

## hardmode

- Origem: https://github.com/viniciuscsouza/pstack, pasta `hardmode/`
- Commit: `3909c029b4b11eaa0f68da5ec4d24c9c666a3e67` (2026-12-05)
- Licença: MIT. Port do [pstack](https://github.com/cursor/plugins/tree/main/pstack) de Lauren Tan, também MIT.
- Alterações locais: nenhuma. O conteúdo é cópia fiel; `scripts/validate-hardmode.sh` passa sem avisos.

Para atualizar, copie a pasta de um checkout do `pstack` sobre `src/v_mcp/skills/hardmode/` e rode:

```bash
bash src/v_mcp/skills/hardmode/scripts/validate-hardmode.sh
uv run pytest
(cd harness && npm test)
```

O port de TypeScript para Python não tocou no conteúdo: os 109 arquivos foram movidos com `git mv` e conferidos contra um manifesto gerado do commit anterior (`eae7990`).

## okf-open-knowledge-format

- Origem: https://github.com/fabricioctelles/skills, pasta `skills/okf-open-knowledge-format`
- Commit: `de8a12dcdd657e2c36eeea2c090c03d101055acb` (2026-12-02)
- Licença: Apache-2.0. Texto integral em `LICENSES/Apache-2.0.txt`, cópia fiel do `LICENSE` daquele commit.
- Nome real da skill: `okf-open-knowledge-format`. Grafias como `okf-knownledge-format` são erro; o nome da pasta, o `name` do frontmatter e as referências usam a forma correta.
- Arquivos (7): `SKILL.md`, `references/conversion.md`, `references/examples.md`, `references/spec-v01.md`, `references/spec-v02.md`, `references/spec-v03.md`, `scripts/validate.sh`.
- Alterações locais: somente no frontmatter do `SKILL.md`.
  - `metadata.date` era um objeto de data YAML (`2026-12-02`); virou a string `"2026-12-02"`.
  - `metadata.upstream` era um mapping aninhado (`repo`, `commit`, `previous`); o SDK descarta a skill inteira nesse formato. Foi achatado em três chaves string, com os valores originais preservados: `upstream_repo`, `upstream_commit`, `upstream_previous`.
  - Todo valor de `metadata` é string, como o contrato exige.
- Corpo do `SKILL.md` e os outros 6 arquivos são cópia byte a byte do commit, conferidos por SHA-256.
- Substituiu `okf-knowledge-bundle`, skill pessoal MIT que vivia neste repositório e foi removida por completo.
- Validação: `scripts/validate.sh` roda sem alteração e sai 0 em um bundle de teste com `index.md` na raiz, `index.md` de subpasta sem frontmatter, um conceito e `log.md`.

Para atualizar, copie a pasta de um checkout de `fabricioctelles/skills` sobre `src/v_mcp/skills/okf-open-knowledge-format/`, reaplique o achatamento do frontmatter e rode:

```bash
uv run python scripts/skills_manifest.py --rev HEAD --prefix src/v_mcp/skills --out tests/fixtures/skills-manifest.json
uv run pytest
(cd harness && npm test)
```

## setup

- Origem: skill local deste repositório (Vinicius Costa), MIT.
- Conteúdo: `SKILL.md` e `templates/AGENTS.md`.
- Alterações locais: a primeira versão do template nasceu do `AGENTS.md` usado para configurar um projeto consumidor; foi portabilizada (sem caminho absoluto de perfil) e passou a cercar o bloco gerenciado com `<!-- vstack:start -->` / `<!-- vstack:end -->`.
- Contrato: a skill só edita o `AGENTS.md` do projeto, dentro dos marcadores. O teste do harness lê `skill://setup/templates/AGENTS.md` e exige os dois nomes de skill (`vstack:hardmode`, `vstack:okf-open-knowledge-format`).

## plano-alinhado

- Origem: https://github.com/lucasmeijer/lucas-skills, pasta `skills/lplan/`, commit `fef030e782c9acc4304d5bbbf185610fb03f0bd9` (o mesmo travado em `skills-lock.json`).
- Licença: MIT, conforme declaração do mantenedor deste repositório em 2026-12-11. O upstream não traz arquivo de licença nesse commit, então esta seção é o registro da licença aplicada à cópia publicada; não há texto de terceiro em `LICENSES/` para esta skill.
- Conteúdo: `SKILL.md` (tradução/adaptação do `lplan` upstream, com `license: MIT` no frontmatter) e `fallback-render.html` (template do modo de apresentação em fallback).
- Alterações locais: seção "Estado e precedência" no topo do `SKILL.md`, que fixa a precedência contra o `hardmode` e contra a skill `requirements`. A cópia em `.agents/skills/` é byte a byte igual à publicada; a igualdade é cobrada por `tests/test_local_skills_sync.py`.

## auditoria-de-contexto

- Origem: skill local deste repositório (Vinicius Costa), MIT.
- Conteúdo (8): `SKILL.md`, `references/classification.md`, `references/ablation.md`, `templates/audit-report.md`, `templates/ablation-config.json`, `scripts/inventory_docs.py`, `scripts/guard_docs.py`, `scripts/context_ablation.py`.
- Contrato: o procedimento canônico é `hardmode/workflows/no-prose.md` e a avaliação é `hardmode/playbooks/eval.md`; a skill adiciona o kit executável (inventário, guard de CI, snapshots A/B/C, relatório) e mantém as salvaguardas contra deletar regra operacional ou de segurança.
- Os scripts são stdlib e não são executados pelo servidor; o agente copia para o projeto, revisa e roda.
- A cópia em `.agents/skills/auditoria-de-contexto/` é byte a byte igual à publicada; a igualdade é cobrada por `tests/test_local_skills_sync.py`.

## Skills autorais locais

`requirements`, `software-design`, `frontend-design`, `cli-design` e `code-review` são de autoria de Vinicius Costa, MIT, sem upstream. A proveniência de cada uma é o histórico deste repositório; alterações locais são os commits que as tocam. A skill `setup` está na seção própria acima.

## Módulos de protocolo

`src/v_mcp/_vendor/shared_skills.py` e `server_skills.py` são cópias de `src/mcp/shared/skills.py` e `src/mcp/server/skills.py` do `modelcontextprotocol/python-sdk` no commit `77001c96f9507be0f4d009b83210a384a5e08bda`, licença MIT. Só a linha de import do módulo compartilhado difere; detalhes e motivo em `src/v_mcp/_vendor/ATTRIBUTION.md`.

## Por que vendorizar em vez de baixar em tempo de execução

O servidor precisa publicar um manifesto estável: URI, tamanho e digest de cada arquivo. Baixar de um repositório mutável a cada conexão quebraria o cache e a verificação do cliente. A cópia fica presa a um commit e é atualizada junto com o servidor.
