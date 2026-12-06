# hardmode-mcp

Servidor MCP que publica o framework de engenharia **hardmode** como skills, usando a extensão oficial [Skills over MCP](https://modelcontextprotocol.io/extensions/skills/overview) (`io.modelcontextprotocol/skills`).

O objetivo é ter um único ponto de configuração para o agente: ele descobre as skills, carrega só o que a tarefa pede e trabalha com o mesmo método em qualquer cliente que fale MCP.

## Skills publicadas

| Skill | Papel | Origem |
| :--- | :--- | :--- |
| `hardmode` | Motor de processo: playbooks, 24 princípios, 31 workflows, verificação na superfície real. | [`viniciuscsouza/pstack`](https://github.com/viniciuscsouza/pstack) |
| `requirements` | Transforma pedido vago em spec verificável antes do código. | este repositório |
| `software-design` | Decide e registra arquitetura: restrições, opções, consequências e ADR. | este repositório |
| `frontend-design` | Desenha UI de produto com hierarquia, estados e acessibilidade. | este repositório |
| `cli-design` | Desenha a superfície de linha de comando, incluindo ajuda, erros e exit codes. | este repositório |
| `code-review` | Revisa diff por risco, com achado citado e veredito. | este repositório |
| `okf-knowledge-bundle` | Wiki do projeto em OKF: conceitos, decisões e conhecimento que o agente lê. | skill pessoal do Vinicius |

O `hardmode` é o motor. As demais entram em pontos específicos:

- `requirements` antes de codar.
- `software-design` quando a decisão cruza módulo, contrato ou dado.
- `frontend-design` e `cli-design` na superfície que o usuário toca.
- `code-review` antes do merge.
- `okf-knowledge-bundle` quando o trabalho produz ou consulta conhecimento do projeto.

Ordem típica: `requirements` → `software-design` → `hardmode` → `frontend-design` ou `cli-design` → `code-review` → `okf-knowledge-bundle` quando houver o que registrar.

## Como o agente usa

1. O cliente chama `skills/list` e recebe nome, descrição e o manifesto de cada skill (URI, tamanho e SHA-256 de cada arquivo).
2. Quando a tarefa combina com uma descrição, o cliente lê o `SKILL.md` por `resources/read` e segue os caminhos relativos (`principles/...`, `playbooks/...`).
3. Nada é baixado antes da hora: cada arquivo só é lido quando o `SKILL.md` o referencia.

Clientes que ainda não implementam a extensão continuam funcionando pelas ferramentas de compatibilidade:

- `list_skills` — catálogo com nome, descrição, URI e quantidade de arquivos.
- `read_skill` — `SKILL.md` completo mais o manifesto.
- `read_skill_file` — qualquer arquivo de apoio pelo URI `skill://`.

As três recusam URI fora do catálogo. Não há leitura do sistema de arquivos fora da pasta de skills.

## Instalação

Requisitos: Node.js 22 ou superior.

No checkout deste repositório:

```bash
npm install
npm run build
node dist/cli.js
```

Instalação global a partir do checkout:

```bash
npm install -g .
hardmode-mcp
```

Depois de publicado no npm, o comando vira `npx -y hardmode-mcp`.

O servidor fala stdio por padrão. `--skills-dir <pasta>` (ou `HARDMODE_SKILLS_DIR`) aponta para outro catálogo de skills.

## Configuração por cliente

### Claude Code

```bash
claude mcp add hardmode -- npx -y hardmode-mcp
```

No checkout local, troque o comando pelo caminho absoluto:

```bash
claude mcp add hardmode -- node /caminho/para/hardmode-mcp/dist/cli.js
```

### Claude Desktop

Em `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "hardmode": {
      "command": "npx",
      "args": ["-y", "hardmode-mcp"]
    }
  }
}
```

### VS Code (Copilot)

Em `.vscode/mcp.json`:

```json
{
  "servers": {
    "hardmode": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "hardmode-mcp"]
    }
  }
}
```

### opencode

Em `opencode.json`:

```json
{
  "mcp": {
    "hardmode": {
      "type": "local",
      "command": ["npx", "-y", "hardmode-mcp"],
      "enabled": true
    }
  }
}
```

### Hermes Agent

```bash
hermes mcp add hardmode --command npx --args -y hardmode-mcp
```

O Hermes ainda não implementa a extensão de skills (PR em andamento). Ele usa as três ferramentas de compatibilidade e enxerga o catálogo do mesmo jeito.

## Adicionar uma skill

1. Crie `skills/<nome>/SKILL.md`. O nome da pasta precisa ser igual ao `name` do frontmatter.
2. Frontmatter com `name` e `description`; `metadata` só aceita strings (mapa de string para string). O SDK rejeita a skill inteira se encontrar lista ou objeto aninhado.
3. Arquivos de apoio em subpastas (`references/`, `templates/`, `scripts/`). O `SKILL.md` referencia por caminho relativo.
4. Rode `npm test`. O teste lê cada arquivo servido e confere tamanho e digest contra o manifesto.

Skills não são executadas no servidor. Scripts publicados servem de referência: o agente copia para o projeto, revisa e roda lá.

## Estrutura

```text
.
├── src/
│   ├── cli.ts          # entrada stdio, --skills-dir, --version
│   └── server.ts       # extensão de skills + ferramentas de compatibilidade
├── skills/
│   ├── hardmode/       # 90 arquivos, cópia fiel do repo pstack
│   ├── requirements/   # SKILL.md + template + referência
│   ├── software-design/
│   ├── frontend-design/
│   ├── cli-design/
│   ├── code-review/
│   └── okf-knowledge-bundle/
├── tests/              # node:test contra o binário real
├── VENDOR.md           # origem, commit e licença do material vendorizado
└── package.json
```

## Desenvolvimento

```bash
npm run build       # tsc
npm test            # build + testes de integração pelo stdio
npm run validate:skills
```

`npm test` sobe o binário em um processo separado e conversa com ele por stdio, como um cliente real. A verificação de tamanho e digest é feita pelo cliente oficial (`@modelcontextprotocol/client`).

## Limites conhecidos

- Transporte HTTP ainda não está exposto neste pacote; só stdio e `--skills-dir`.
- Scripts de skill não são executáveis pelo servidor. Isso é intencional: eles manipulam o repositório do projeto, não a máquina do servidor.
- A extensão Skills over MCP está em beta. O servidor pina `@modelcontextprotocol/server` em `2.4.0`; atualizações exigem rodar a suíte de novo.

## Licença

MIT. O material vendorizado mantém a licença e a atribuição de origem em [VENDOR.md](VENDOR.md).
