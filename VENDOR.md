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

## okf-knowledge-bundle

- Origem: skill pessoal do Vinicius Costa, mantida no perfil Hermes `assistente_vinicius`
- Licença: MIT
- Alterações locais: o frontmatter `metadata.hermes` (tags e `related_skills` como listas) foi achatado para duas strings. A especificação Agent Skills exige que `metadata` mapeie strings para strings. O conteúdo do corpo não mudou.

## Módulos de protocolo

`src/v_mcp/_vendor/shared_skills.py` e `server_skills.py` são cópias de `src/mcp/shared/skills.py` e `src/mcp/server/skills.py` do `modelcontextprotocol/python-sdk` no commit `77001c96f9507be0f4d009b83210a384a5e08bda`, licença MIT. Só a linha de import do módulo compartilhado difere; detalhes e motivo em `src/v_mcp/_vendor/ATTRIBUTION.md`.

## Por que vendorizar em vez de baixar em tempo de execução

O servidor precisa publicar um manifesto estável: URI, tamanho e digest de cada arquivo. Baixar de um repositório mutável a cada conexão quebraria o cache e a verificação do cliente. A cópia fica presa a um commit e é atualizada junto com o servidor.
