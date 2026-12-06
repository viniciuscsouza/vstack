# AGENTS.md

Regras para agentes que trabalham neste repositório.

## O que é

Servidor MCP em Python que publica skills de engenharia. A extensão `io.modelcontextprotocol/skills` serve `src/v_mcp/skills/<nome>/`; três ferramentas (`list_skills`, `read_skill`, `read_skill_file`) cobrem clientes que não negociam a extensão. Transporte: somente stdio.

## Comandos

```bash
uv sync
uv run v-mcp --version   # 0.3.0
uv run pytest            # unidade + integração por stdio (processo real)
bash src/v_mcp/skills/hardmode/scripts/validate-hardmode.sh

(cd harness && npm install && npm test)   # cliente TS oficial contra o binário
```

## Regras

- **Não edite `src/v_mcp/skills/hardmode/` sem atualizar `VENDOR.md`.** É cópia fiel de um commit do `pstack`; divergência silenciosa quebra a atualização. Rode o validador e os testes depois.
- **A suíte trava os bytes.** `tests/fixtures/skills-manifest.json` foi gerado do commit anterior ao port Python. Qualquer edição em skill vendorizada falha `tests/test_skills_preserved.py`; regenere com `python scripts/skills_manifest.py --rev <rev> --out tests/fixtures/skills-manifest.json` só quando a mudança de conteúdo for intencional.
- **`name` do frontmatter é igual ao nome da pasta.** `metadata` só aceita strings; o manifesto é publicado como JSON.
- **Toda skill nova entra com teste.** O teste percorre o catálogo, confere tamanho e digest de cada arquivo e exige a lista exata de skills em `tests/test_catalog.py`.
- **`mcp==2.3.0` é pin duro.** `src/v_mcp/_vendor/` porta dois módulos dessa linha do SDK; subir a versão exige re-vendorizar com `python scripts/vendor_skills_modules.py <checkout>` e repetir a suíte inteira, incluindo o harness Node.
- **A extensão é anunciada nas duas eras.** `mcp==2.3.0` tira `capabilities.extensions` do handshake legado; `_advertise_legacy_extensions` recoloca. Não remova o shim sem provar `supported: true` no cliente oficial default; teste as duas eras, como `tests/test_wire.py` faz.
- **Sem execução no servidor.** Scripts de skill são dados, não comandos. Não adicione ferramenta que execute arquivo publicado pela skill.
- **Nada de HTTP.** Nenhum host/porta/transporte alternativo. `stdout` é protocolo; log vai para `stderr`.
- **Idioma:** documentação e mensagens em PT-BR; código, nomes e commits em inglês.
