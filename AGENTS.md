# AGENTS.md

Regras para agentes que trabalham neste repositório.

## O que é

Servidor MCP em TypeScript que publica skills de engenharia. A extensão `io.modelcontextprotocol/skills` serve `skills/<nome>/`; três ferramentas (`list_skills`, `read_skill`, `read_skill_file`) cobrem clientes que não implementam a extensão.

## Comandos

```bash
npm install
npm run build
npm test                 # build + integração por stdio com o cliente oficial
npm run validate:skills  # validador interno do hardmode
npm run check            # os dois
```

## Regras

- **Não edite `skills/hardmode/` sem atualizar `VENDOR.md`.** É cópia fiel de um commit do `pstack`; divergência silenciosa quebra a atualização. Rode o validador e os testes depois.
- **`name` do frontmatter é igual ao nome da pasta.** `metadata` só aceita strings; lista ou objeto aninhado faz o SDK descartar a skill inteira.
- **Toda skill nova entra com teste.** O teste existente percorre o catálogo e confere tamanho e digest de cada arquivo; basta a pasta aparecer em `skills/`.
- **SDK pinado.** `@modelcontextprotocol/server` e `@modelcontextprotocol/client` ficam em `2.4.0`. Subir versão exige rodar `npm run check` e conferir o formato do manifesto.
- **Sem execução no servidor.** Scripts de skill são dados, não comandos. Não adicione ferramenta que execute arquivo publicado pela skill.
- **Idioma:** documentação e mensagens em PT-BR; código, nomes e commits em inglês.
