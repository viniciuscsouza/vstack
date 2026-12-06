# Proveniência do material vendorizado

## hardmode

- Origem: https://github.com/viniciuscsouza/pstack, pasta `hardmode/`
- Commit: `3909c029b4b11eaa0f68da5ec4d24c9c666a3e67` (2026-12-05)
- Licença: MIT. Port do [pstack](https://github.com/cursor/plugins/tree/main/pstack) de Lauren Tan, também MIT.
- Alterações locais: nenhuma. O conteúdo é cópia fiel; `scripts/validate-hardmode.sh` passa sem avisos.

Para atualizar, copie a pasta de um checkout do `pstack` sobre `skills/hardmode/` e rode:

```bash
bash skills/hardmode/scripts/validate-hardmode.sh
npm test
```

## okf-knowledge-bundle

- Origem: skill pessoal do Vinicius Costa, mantida no perfil Hermes `assistente_vinicius`
- Licença: MIT
- Alterações locais: o frontmatter `metadata.hermes` (tags e `related_skills` como listas) foi achatado para duas strings. A especificação Agent Skills exige que `metadata` mapeie strings para strings; o SDK ignora a skill inteira quando encontra lista ou objeto aninhado. O conteúdo do corpo não mudou.

## Por que vendorizar em vez de baixar em tempo de execução

O servidor precisa publicar um manifesto estável: URI, tamanho e digest de cada arquivo. Baixar de um repositório mutável a cada conexão quebraria o cache e a verificação do cliente. A cópia fica presa a um commit e é atualizada junto com o servidor.
