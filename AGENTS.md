# AGENTS.md

Regras para agentes que trabalham neste repositório.

## O que é

Servidor MCP em Python 3.12 e 3.13 (`requires-python >=3.12,<3.14`; `v-mcp`, gerenciado por `uv` com `mcp==2.3.0`) que publica skills de engenharia. A extensão `io.modelcontextprotocol/skills` serve `src/v_mcp/skills/<nome>/`, e as ferramentas `list_skills`, `read_skill` e `read_skill_file` atendem clientes que não negociam a extensão. O transporte é somente stdio.

## Skills locais em `.agents/`

Este repositório separa as skills para agentes que trabalham **neste projeto** (`.agents/skills/`) do catálogo publicado pelo servidor `v-mcp` (`src/v_mcp/skills/`).

Antes de seguir qualquer skill local, leia o arquivo `.agents/skills/<nome>/SKILL.md` inteiro e todos os arquivos relativos que ele referenciar. Não trabalhe de memória sobre o conteúdo das skills.

| Skill | Arquivo de entrada | Quando usar |
| :--- | :--- | :--- |
| `hardmode` | `.agents/skills/hardmode/SKILL.md` | Em toda tarefa de engenharia: playbooks, checklist, princípios sob demanda, workflows (`technical-writing.md`, `prose-cleanup.md`, `code-cleanup.md`, `blast-radius.md`) e verificação na superfície real. Fica ativa pela sessão inteira. |
| `okf-open-knowledge-format` | `.agents/skills/okf-open-knowledge-format/SKILL.md` | Sempre que ler, criar, enriquecer ou validar o knowledge base em `docs/` no padrão OKF v0.3. |
| `plano-alinhado` | `.agents/skills/plano-alinhado/SKILL.md` | Quando o usuário pedir um `lplan`, plano por propostas numeradas ou alinhamento prévio de arquitetura/implementação antes de editar código. |
| `auditoria-de-contexto` | `.agents/skills/auditoria-de-contexto/SKILL.md` | Ao auditar e enxugar instruções para agentes, convertendo regras verificáveis em lints, tipos ou testes. |

As skills locais compartilhadas com o catálogo publicado são byte a byte iguais às de `src/v_mcp/skills/`; `tests/test_local_skills_sync.py` cobra essa igualdade. O `skills-lock.json` registra as importações originais de quando as skills entraram, não a sincronia corrente. Não altere arquivos de `.agents/skills/` em tarefas que não tratam da atualização dessas skills.

## Knowledge base em `docs/`

O diretório `docs/` contém o knowledge base do projeto no formato Open Knowledge Format (OKF v0.3).

### Leitura

Antes de alterar arquitetura, protocolo, catálogo de skills ou regras de vendorização, abra `docs/index.md` e siga os índices de subpasta apenas até os conceitos relevantes à tarefa.

### Quando atualizar

Atualize `docs/` na mesma tarefa sempre que mudar:

- arquitetura ou contrato dos módulos em `src/v_mcp/`;
- CLI (`v-mcp`), superfície MCP ou fallback tools;
- catálogo publicado em `src/v_mcp/skills/` ou skills locais em `.agents/skills/`;
- vendorização (`VENDOR.md`, `LICENSES/`, `src/v_mcp/_vendor/`), pin de `mcp` ou procedimentos de verificação.

### Regras de manutenção (OKF v0.3)

- **Siga a skill:** use `.agents/skills/okf-open-knowledge-format/SKILL.md` e aplique `.agents/skills/hardmode/workflows/technical-writing.md` e `prose-cleanup.md`.
- **Frontmatter dos conceitos:** mantenha YAML 1.2 válido com `type`, `title`, `description`, `tags` (sempre lista YAML, nunca string separada por vírgula), `status` (`stable`, `draft` ou `deprecated`), `generated: { by: "<producer>/<version>", at: "<RFC 3339 UTC>" }` e `sources` (cada item com `id`, `resource` e `title`, citado no corpo com `[^id]` e definição `[^id]: <title>`).
- **Confiança e autoria:** nunca fabrique `verified` com `human:`. Em reescrita relevante de conteúdo, atualize `generated.at` em UTC e mantenha eventos `verified` anteriores apenas como histórico (eles deixam de ser vigentes até nova revisão humana). Não altere `generated.at` em ajustes só de formatação ou reparo de link.
- **Ciclo de vida:** não apague conceitos obsoletos em silêncio; defina `status: deprecated` e preencha `superseded_by: /caminho/do/substituto.md` quando houver substituto.
- **Fatos reais:** não invente `stale_after`, URLs, contagens ou comportamentos não verificados no código. Use descritores de escopo em `sources[].resource` para arquivos do repositório (não use `../` saindo de `docs/`).
- **Arquivos reservados:** preserve o frontmatter de `docs/index.md` (`okf_version: "0.3"`, `title`, `description`, `license`); nunca coloque frontmatter em `index.md` de subpastas nem em `docs/log.md`; mantenha cada `index.md` de subpasta alinhado à `description` dos seus conceitos; registre toda mudança relevante no topo de `docs/log.md` sob `## YYYY-MM-DD`.
- **Validação obrigatória:** rode `bash .agents/skills/okf-open-knowledge-format/scripts/validate.sh docs` após editar `docs/` e confirme zero erros antes de encerrar.

## Comandos

```bash
uv sync
uv run v-mcp --version   # 0.3.0
uv run pytest            # unidade + integração por stdio (processo real)
bash src/v_mcp/skills/hardmode/scripts/validate-hardmode.sh
bash .agents/skills/okf-open-knowledge-format/scripts/validate.sh docs

(cd harness && npm install && npm test)   # cliente TS oficial contra o binário
```

## Regras do repositório

- **Não edite `src/v_mcp/skills/hardmode/` sem atualizar `VENDOR.md`.** É cópia fiel de um commit do `pstack`; divergência silenciosa quebra a atualização. Rode o validador do `hardmode` e os testes depois.
- **A suíte trava os bytes.** `tests/fixtures/skills-manifest.json` cobre todos os arquivos publicados do catálogo. Qualquer edição em skill publicada falha `tests/test_skills_preserved.py`; regenere com `uv run python scripts/skills_manifest.py --rev HEAD --prefix src/v_mcp/skills --out tests/fixtures/skills-manifest.json` só quando a mudança de conteúdo for intencional, registre no `VENDOR.md` e atualize `docs/`.
- **Material de terceiro tem licença no repo.** Skill vendorizada traz commit de origem em `VENDOR.md` e o texto da licença em `LICENSES/`. `hardmode` é MIT do `pstack`; `okf-open-knowledge-format` é Apache-2.0 do `fabricioctelles/skills` (incluída no wheel via `pyproject.toml`).
- **`setup` publica o `AGENTS.md` de projetos consumidores.** O template em `src/v_mcp/skills/setup/templates/AGENTS.md` é a fonte do bloco gerenciado (não confundir com este `AGENTS.md` raiz). Ele precisa citar `vstack:hardmode` e `vstack:okf-open-knowledge-format`, manter os marcadores `<!-- vstack:start -->` / `<!-- vstack:end -->` e continuar portátil, sem caminho absoluto de perfil.
- **`name` do frontmatter é igual ao nome da pasta.** Em `src/v_mcp/skills/`, o nome da pasta segue `^[a-z0-9]+(?:-[a-z0-9]+)*$`, o frontmatter aceita apenas valores serializáveis em JSON e `metadata` só aceita strings.
- **Toda skill nova no catálogo entra com teste.** Commite a skill, regenere `tests/fixtures/skills-manifest.json` (a fonte única das contagens; testes e harness derivam dela), confirme que `tests/test_local_skills_sync.py` cobre a cópia local quando houver, e atualize `VENDOR.md`, `LICENSE` e `docs/`. Skill sem licença de origem localizada não entra no catálogo publicado.
- **`mcp==2.3.0` é pin duro.** `src/v_mcp/_vendor/` porta `shared_skills.py` e `server_skills.py` dessa linha do SDK; subir a versão exige re-vendorizar com `uv run python scripts/vendor_skills_modules.py <checkout>` e repetir a suíte inteira, incluindo o harness Node.
- **A extensão é anunciada nas duas eras.** `mcp==2.3.0` remove `capabilities.extensions` do handshake legado (`initialize`); `_advertise_legacy_extensions` recoloca. Não remova o shim sem provar `supported: true` no cliente oficial padrão e testar as duas eras (`tests/test_wire.py` e `harness/skills.test.mjs`).
- **Sem execução no servidor.** Scripts de skill são dados, não comandos. Não adicione ferramenta que execute arquivo publicado pela skill.
- **Nada de HTTP.** Nenhum host, porta ou transporte alternativo. `stdout` é protocolo; diagnóstico vai para `stderr`.
- **Idioma:** documentação, `docs/` e mensagens de erro/ajuda em PT-BR; código, identificadores e commits em inglês.
