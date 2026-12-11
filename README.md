# vstack

Servidor MCP local que publica o framework de engenharia vstack como skills de agente. Fala **somente stdio**: o host inicia o processo, negocia por `stdin`/`stdout` e nada escuta em porta.

Pacote Python `v-mcp`, módulo `v_mcp`, console script `v-mcp`, versão `0.4.0`, Python 3.12+ gerenciado por `uv`.

## Instalação

```bash
# direto do repositório (o pacote ainda não está no PyPI)
uv tool install git+https://github.com/viniciuscsouza/vstack

# ou, para trabalhar no servidor
git clone https://github.com/viniciuscsouza/vstack && cd vstack
uv sync
```

Confira:

```bash
v-mcp --version   # 0.4.0
```

## Uso

```bash
v-mcp                         # stdio, catálogo instalado no pacote
v-mcp --skills-dir ./skills   # outro catálogo
V_MCP_SKILLS_DIR=./skills v-mcp
```

Precedência da pasta de skills: `--skills-dir` → `V_MCP_SKILLS_DIR` → catálogo dentro do pacote.

`stdout` é o protocolo. Todo diagnóstico vai para `stderr`; catálogo inválido encerra com código 1 e a mensagem no `stderr`, sem escrever nada no `stdout`.

## Catálogo

| Skill | Arquivos | Função |
| :--- | --: | :--- |
| `hardmode` | 90 | Motor de engenharia: playbooks, princípios, verificação na superfície real |
| `okf-open-knowledge-format` | 7 | Open Knowledge Format (OKF v0.3): bundle de conhecimento para agentes |
| `requirements` | 3 | Pedido vago → spec verificável |
| `software-design` | 3 | Decisão de arquitetura e ADR |
| `frontend-design` | 3 | Interface de produto com estados completos |
| `cli-design` | 3 | Gramática, flags, erros e `--json` de CLI |
| `code-review` | 3 | Revisão de diff por risco, com evidência |
| `context-audit` | 8 | Auditoria de docs de agentes, prosa em checks e ablação A/B/C |
| `setup` | 2 | Cria ou atualiza o `AGENTS.md` do projeto, preservando as regras locais |

122 arquivos, servidos byte a byte como estão no repositório.

A skill `setup` publica o template do `AGENTS.md` que faz o agente carregar `vstack:hardmode` e `vstack:okf-open-knowledge-format` em todo turno. Ela só edita esse arquivo, dentro dos marcadores `<!-- vstack:start -->` / `<!-- vstack:end -->`, e preserva o resto do conteúdo do projeto.

A skill `context-audit` audita o texto voltado a agentes, converte prosa mecânica em lint/tipo/teste, apaga planos e duplicatas e roda uma ablação A/B/C com juiz cego. Os scripts são stdlib e rodam no projeto do usuário, não no servidor.

## Skills over MCP

O servidor declara a extensão `io.modelcontextprotocol/skills` (SEP-2640) e serve:

| Método | O que devolve |
| :--- | :--- |
| `skills/list` | Skills com URI do `SKILL.md`, frontmatter e manifesto completo |
| `skills/get` | Uma skill pelo URI do `SKILL.md` |
| `resources/read` | O conteúdo de qualquer arquivo do manifesto |
| `resources/directory/read` | Filhos diretos de uma pasta de skill (`directoryRead: true`) |

Cada entrada do manifesto traz `uri`, `size` e `digest` (`sha256:` + 64 hex). O servidor relê o arquivo a cada leitura e recusa servir bytes que não batem com o digest publicado: arquivo editado depois do startup gera erro, não silêncio.

**A extensão é anunciada nas duas eras.** O SDK Python 2.3.0 remove `capabilities.extensions` do `InitializeResult` legado (`initialize`, 2025-11-25), e é essa a era que os hosts atuais falam por padrão. O servidor recoloca a capacidade nesse handshake (`_advertise_legacy_extensions`), então o `SkillsClient` oficial enxerga `supported: true` sem negociação especial. Clientes modernos (`server/discover`, 2026-07-28) recebem a capacidade pelo caminho normal do SDK. As ferramentas de fallback continuam para hosts que só expõem tools.

### Ferramentas de fallback

Hosts que só enxergam ferramentas recebem o mesmo catálogo por estas três rotas, todas `readOnlyHint: true`:

| Ferramenta | Entrada | Saída |
| :--- | :--- | :--- |
| `list_skills` | — | Nome, descrição, URI do `SKILL.md`, contagem de arquivos |
| `read_skill` | `name` | `SKILL.md` inteiro + manifesto (`uri`, `size`, `digest`) |
| `read_skill_file` | `uri` | Conteúdo do arquivo, `mimeType` e skill de origem |

Recusa URI fora do catálogo, com `..`, com esquema diferente de `skill://`, pasta e nome inexistente. Nenhuma ferramenta abre caminho arbitrário do sistema de arquivos e nenhuma executa o que publica: os scripts das skills são dados para o projeto do usuário, não comandos do servidor.

## Configuração por host

Todos usam stdio e o binário `v-mcp`. Se ele estiver em `~/.local/bin`, confirme que esse diretório está no `PATH` do host.

**Claude Code**

```bash
claude mcp add vstack -- v-mcp
```

ou em `.mcp.json` do projeto:

```json
{
  "mcpServers": {
    "vstack": { "type": "stdio", "command": "v-mcp", "args": [] }
  }
}
```

**VS Code** — `.vscode/mcp.json`:

```json
{
  "servers": {
    "vstack": { "type": "stdio", "command": "v-mcp", "args": [] }
  }
}
```

**opencode** — `opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "vstack": { "type": "local", "command": ["v-mcp"], "enabled": true }
  }
}
```

**Hermes** — `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  vstack:
    command: "v-mcp"
    args: []
    # catálogo alternativo: o Hermes não repassa o ambiente todo, então vai em env
    # env:
    #   V_MCP_SKILLS_DIR: "/caminho/para/skills"
```

## Verificação

```bash
uv run pytest                                   # 64 testes: unidade, wire e preservação
cd harness && npm install && npm test           # cliente TS oficial contra o binário Python
uv build && python scripts/inspect_wheel.py dist/v_mcp-0.4.0-py3-none-any.whl
```

O harness é a prova de interoperabilidade: `@modelcontextprotocol/client` 2.4.0 com `SkillsClient` fala stdio com o binário Python e exige `supported: true`, 9 skills, 122 arquivos com `verified: true`, `directoryRead`, o template `skill://setup/templates/AGENTS.md` com os dois nomes de skill, fallback funcionando e recusa de `skill://hardmode/../package.json`.

Prova manual da extensão, sem cliente especial:

```bash
npx @modelcontextprotocol/inspector --cli --protocol-era modern v-mcp --method skills/list
```

## Estrutura

```text
src/v_mcp/
├── cli.py              # argparse, stdio, --version/--help/--skills-dir
├── server.py           # MCPServer + extensão Skills + ferramentas de fallback
├── catalog.py          # carrega skills, manifesto com SHA-256, leitura verificada
├── frontmatter.py      # frontmatter YAML do SKILL.md
├── uri.py              # URIs skill://
├── _vendor/            # módulos de protocolo do SDK oficial (ver ATTRIBUTION.md)
└── skills/             # as 9 skills vendorizadas (122 arquivos)
tests/                  # pytest: catálogo, fio, CLI, preservação byte a byte
harness/                # cliente TypeScript oficial (dev, fora do pacote)
scripts/                # manifesto dourado, re-vendorização, inspeção do wheel
LICENSES/               # texto de licença de material vendorizado (Apache-2.0)
```

## Adicionar uma skill

1. Crie `src/v_mcp/skills/<nome>/SKILL.md`. O nome da pasta precisa ser igual ao `name` do frontmatter.
2. Frontmatter com `name` e `description`; `metadata` só aceita strings.
3. Arquivos de apoio em subpastas (`references/`, `templates/`, `scripts/`), referenciados por caminho relativo no `SKILL.md`.
4. Rode `uv run pytest` e o harness. O teste percorre o catálogo e confere tamanho e digest de cada arquivo, além de exigir a lista exata de skills.

## Limites conhecidos

- Somente stdio. Não há transporte HTTP/SSE, nem `--host`/`--port`.
- O servidor lê o catálogo uma vez no startup. Editar uma skill exige reiniciar o processo; um arquivo alterado com o processo vivo é recusado, não servido.
- `mcp==2.3.0` é pin duro: `_vendor/` depende da forma exata das APIs dessa versão.
- Sem publicação no PyPI.

## Procedência e licença

Código MIT, ver `LICENSE`. As skills vêm do `pstack` (MIT), do `fabricioctelles/skills` (Apache-2.0, texto em `LICENSES/Apache-2.0.txt`) e de skills locais deste repositório; origem, commit, arquivos e alterações estão em `VENDOR.md`. Os dois módulos de protocolo em `src/v_mcp/_vendor/` vêm do SDK Python oficial (MIT), documentados em `src/v_mcp/_vendor/ATTRIBUTION.md`.
