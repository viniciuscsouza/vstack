# AGENTS.md

<!-- vstack:start -->
## Servidor MCP vstack

Este projeto usa o servidor MCP local `vstack`, que publica o framework de engenharia como skills. Toda tarefa de engenharia começa nele.

O servidor fala stdio, roda na máquina local e não expõe porta. O host inicia o processo; o agente não sobe o servidor por conta própria.

## Regra principal

Sempre use as skills `vstack:hardmode` e `vstack:okf-open-knowledge-format`.

- `vstack:hardmode` é o motor de processo: playbook, checklist, princípios e verificação. Fica ativa pela sessão inteira.
- `vstack:okf-open-knowledge-format` é o formato do conhecimento durável: wiki do projeto, bundle de decisões, documentação que o agente lê depois.

Antes de planejar, codar, revisar, desenhar ou documentar, carregue essas duas skills e leia o `SKILL.md` inteiro. As demais skills entram por roteamento, conforme a seção "Ordem de uso". Não trabalhe de memória sobre o conteúdo das skills.

Se o servidor não estiver disponível, pare e avise. Não invente o conteúdo do `hardmode` nem siga um processo parecido por conta própria.

## Como saber se está conectado

O host expõe uma destas duas superfícies:

- **Skills over MCP:** o host lista as skills nativamente, com `skills/list` e `resources/read`.
- **Ferramentas de fallback:** `list_skills`, `read_skill` e `read_skill_file`.

Se nenhuma das duas aparecer, o servidor não está conectado. Peça ao humano para conectar e mostre o comando do host dele:

```bash
# Hermes, com o binário no PATH
hermes mcp add vstack --command v-mcp

# Hermes, a partir do checkout (ajuste o caminho)
hermes mcp add vstack --command uv --args --directory /caminho/para/vstack run v-mcp

# Claude Code
claude mcp add vstack -- v-mcp

# VS Code: crie .vscode/mcp.json com o bloco abaixo
# { "servers": { "vstack": { "type": "stdio", "command": "v-mcp" } } }

# opencode: some ao opencode.json
# { "mcp": { "vstack": { "type": "local", "command": ["v-mcp"], "enabled": true } } }
```

Depois da conexão, comece de novo pela skill de entrada. Não continue a tarefa com o processo antigo.

## Ordem de uso

1. **`vstack:hardmode`** antes de qualquer trabalho de engenharia. É o motor de processo: playbook, checklist, princípios e verificação. Fica ativa pela sessão.
2. **`vstack:okf-open-knowledge-format`** quando o trabalho produz ou consulta conhecimento durável: bundle, wiki, decisão registrada, documentação para agente.
3. **`requirements`** quando o pedido é vago ou o critério de pronto não está claro. Roda antes do código.
4. **`plano-alinhado`** quando o usuário pede um `lplan` ou plano por propostas numeradas. Roda antes do código e suspende a autonomia do `hardmode` até ele responder `implementar` ou aceitar as propostas.
5. **`software-design`** quando a decisão cruza módulo, contrato, dado ou auth.
6. **`frontend-design`** para tela, fluxo visual e acessibilidade. **`cli-design`** para comando, flag, ajuda e exit code.
7. **`code-review`** antes de merge, com achado citado e veredito.
8. **`auditoria-de-contexto`** para enxugar texto voltado a agentes, convertendo regra verificável em check executável antes de podar prosa.
9. **`setup`** para criar ou atualizar este arquivo sem perder as regras do projeto.

Os nomes acima são os nomes exatos do catálogo. O prefixo `vstack:` nas duas primeiras é convenção de leitura deste template; `list_skills` devolve os nomes nus (`hardmode`, `okf-open-knowledge-format`).

Leia só a skill que a tarefa pede, mais os arquivos que o `SKILL.md` referenciar. Não carregue o catálogo inteiro.

## Como ler uma skill

**Com a extensão:**

1. Liste as skills e pegue o URI do `SKILL.md`.
2. Leia `skill://<nome>/SKILL.md` por `resources/read`.
3. Resolva os caminhos relativos contra a raiz da skill (`principles/...`, `playbooks/...`, `references/...`) e leia cada um antes de usar.

**Com as ferramentas de fallback:**

1. `list_skills` para o catálogo.
2. `read_skill` com o nome exato para o `SKILL.md` e o manifesto.
3. `read_skill_file` com o URI do manifesto para qualquer arquivo de apoio.

O manifesto traz `uri`, `size` e `digest`. Se uma leitura falhar ou o digest não bater, pare e reporte. Não siga com conteúdo parcial.

## Limites do servidor

- As skills são somente leitura. Não edite `src/v_mcp/skills` a partir de um projeto consumidor.
- O servidor não executa scripts de skill. Se a skill pedir um script, copie para o projeto, revise e rode no projeto.
- Não há HTTP, autenticação remota nem execução em nuvem. É stdio local.
- Se precisar da versão, rode `v-mcp --version` ou leia `serverInfo` no handshake.

## Falha explícita

Pare e reporte quando:

- o servidor não estiver conectado;
- uma skill necessária não existir no catálogo;
- um arquivo do manifesto não puder ser lido ou o digest não bater;
- o host só oferecer ferramentas e a tarefa exigir um recurso que elas não cobrem.

Diga o que faltou, qual comando resolve e o que não foi feito. Nunca substitua a skill por uma lembrança vaga.

## Critério de pronto

- A skill foi lida nesta sessão, não citada de memória.
- O playbook e os princípios aplicáveis foram seguidos.
- A verificação aconteceu na superfície real, com comando ou evidência.
- O relatório final nomeia a skill usada e o que foi verificado.

## Tarefas fora do escopo

Pergunta conceitual, conversa ou ajuste de uma linha não exige o framework inteiro. Ainda assim, se a resposta citar prática de engenharia, ela vem do `vstack:hardmode`, não de improviso.
<!-- vstack:end -->
