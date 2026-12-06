---
name: setup
description: "Cria ou atualiza o AGENTS.md do projeto para usar as skills vstack:hardmode e vstack:okf-open-knowledge-format. Idempotente, preserva as regras existentes."
version: 1.0.0
author: Vinicius Costa
license: MIT
metadata:
  tags: "setup, agents-md, vstack, hardmode, okf"
  related_skills: "hardmode, okf-open-knowledge-format"
---

# Setup

Grava no `AGENTS.md` do projeto a regra que faz o agente carregar `vstack:hardmode` e `vstack:okf-open-knowledge-format` antes de trabalhar. O arquivo é do projeto, não da skill: o `AGENTS.md` sobrevive ao servidor, ao host e à sessão.

## Quando usar

- O projeto ainda não tem `AGENTS.md` e precisa das regras do vstack desde o primeiro turno.
- O `AGENTS.md` existe, mas não cita o `vstack`, ou cita uma skill que mudou de nome.
- O bloco gerenciado está desatualizado em relação a este template.
- O humano pediu explicitamente para "configurar o projeto para o vstack".

Não use para configurar o host: registro do servidor MCP, `PATH`, `~/.hermes/config.yaml`, `.mcp.json` e `.env` não são assunto desta skill.

## Regras duras

- **Só edita `AGENTS.md`.** Nenhum outro arquivo é criado, movido ou apagado. Nada de `.env`, config de host, `package.json` ou `.gitignore`.
- **Nunca sobrescreve o arquivo inteiro** quando ele já existe. O conteúdo fora de `<!-- vstack:start -->` e `<!-- vstack:end -->` é do projeto e não pode ser reescrito, reordenado ou reformatado.
- **Preserva as regras do projeto.** Regra local, comando, convenção de idioma, aviso de segurança: tudo continua onde está. Se o `AGENTS.md` já proíbe algo, a skill não revoga.
- **Idempotente.** Rodar duas vezes produz o mesmo arquivo. A segunda execução relata `atualizado: false` e diff vazio.
- **Marcadores únicos.** Um par `<!-- vstack:start -->` / `<!-- vstack:end -->` por arquivo. Par duplicado, órfão ou fora de ordem é erro: pare e reporte, não conserte adivinhando.
- **Não inventa configuração de host.** O comando de conexão no template é exemplo. Não invente caminho, porta, binário ou variável: se o projeto usa outro caminho, o humano corrige.
- **Não apaga seção antiga em silêncio.** Uma seção `## Servidor MCP vstack` sem marcadores é absorvida pelo bloco novo; o conteúdo dela que não estiver no template só some se o humano autorizar.

## Procedimento

1. **Ache a raiz do projeto.**

   ```bash
   git rev-parse --show-toplevel
   ```

   Sem repositório git, use o diretório de trabalho atual. O `AGENTS.md` fica na raiz.

2. **Leia o template desta skill.** `templates/AGENTS.md`, relativo à raiz da skill, é a fonte do bloco gerenciado. Leia inteiro antes de escrever.

3. **Leia o `AGENTS.md` do projeto**, se existir. Guarde o texto original: ele é o que você vai comparar no fim.

4. **Localize os marcadores.** Procure `<!-- vstack:start -->` e `<!-- vstack:end -->`.

5. **Escolha o caminho:**

   - **Marcadores presentes:** substitua só o trecho entre eles, inclusive os marcadores. Todo o resto fica byte a byte igual.
   - **Arquivo existe sem marcadores:** insira o bloco depois do primeiro cabeçalho H1 (`# Título`), com uma linha em branco de separação. Se o arquivo não tiver H1, insira no topo.
   - **Arquivo não existe:** crie com o template inteiro, H1 incluído.

6. **Absorva a seção antiga.** Se já existir um `## Servidor MCP vstack` fora dos marcadores, ele não pode virar dois blocos iguais. Remova a seção antiga apenas quando o conteúdo dela estiver coberto pelo template; se houver algo exclusivo, mantenha e acrescente o bloco novo, avisando no relatório.

7. **Escreva uma vez.** Prefira reescrever o arquivo inteiro em uma única operação, montando `antes + bloco_novo + depois`, a aplicar remendos sucessivos. Preserve o fim de linha e o encoding originais (UTF-8, `\n`).

## Verificação

Execute antes de relatar. Não declare pronto sem os quatro itens:

1. **Releia o arquivo gravado** e confirme que existe e não está vazio.
2. **Exija os dois nomes:** o texto contém `vstack:hardmode` e `vstack:okf-open-knowledge-format`. Um sem o outro é falha.
3. **Conte os marcadores:** exatamente um `<!-- vstack:start -->` e um `<!-- vstack:end -->`, na ordem certa.
4. **Confira o diff:** `git diff -- AGENTS.md` mostra mudança apenas dentro do bloco. Linha alterada fora dos marcadores significa que a skill quebrou a regra dura, e o correto é reverter e refazer.

Se o projeto não for repositório git, compare o texto guardado no passo 3 com o gravado e mostre o recorte que mudou.

## Relatório

Responda em PT-BR, curto, com:

- **Caminho:** absoluto do `AGENTS.md`.
- **Ação:** `criado` ou `atualizado` (ou `atualizado: false` quando já estava igual).
- **Linhas:** total antes e depois.
- **Preservado:** o que ficou intacto fora do bloco (título, regras locais, comandos do projeto).
- **Ressalvas:** seção antiga absorvida, marcador consertado, conteúdo exclusivo mantido, ou "nenhuma".

## Limites

Esta skill escreve `AGENTS.md` e mais nada. Não instala o servidor, não registra o MCP no host, não edita `.env`, não sobe processo e não valida se o `vstack` está conectado — para isso, o `AGENTS.md` já traz a seção de detecção e o comando de conexão de cada host.
