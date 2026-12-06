---
name: requirements
description: "Transforma pedido vago em spec verificável antes de codar: problema, não-objetivos, critérios de aceite falsificáveis e perguntas que mudam escopo."
version: 1.0.0
author: Vinicius Costa
license: MIT
metadata:
  tags: "requirements, specification, acceptance-criteria, product, okf"
  related_skills: "hardmode, okf-open-knowledge-format, software-design"
---

# Requirements

Converte pedido em requisito verificável. Roda antes de qualquer playbook do `hardmode`. A saída é uma spec curta com dono, não-objetivos e critérios que falham de forma observável.

## Quando usar

- O pedido cabe em uma frase e ninguém sabe o que conta como pronto ("melhora a busca", "deixa o checkout mais rápido").
- Feature nova, mudança de contrato de API, alteração de fluxo que o usuário percebe.
- Antes do playbook `feature`, `refactoring` ou `multi-phase-plan` da skill `hardmode`.
- Não use em bug com causa localizada. Isso é `bug-fix` no `hardmode`, e o sintoma reprodutível já é o critério.

## Regras duras

1. **Separe problema de solução antes de escrever o primeiro requisito.** Solução colocada no lugar do problema esconde o requisito real e fecha alternativas sem discussão.
2. **Escreva não-objetivos explícitos, cada um com o motivo de estar fora.** Sem essa lista, qualquer pedido vizinho entra no escopo e o prazo vira ficção.
3. **Todo critério de aceite tem que falhar de forma observável.** Critério que não pode falhar em um teste concreto não é critério, é intenção.
4. **Pergunte ao usuário só o que muda escopo, no máximo 5 perguntas por rodada, cada uma com opção padrão declarada.** Pergunta sem padrão bloqueia a execução; pergunta que não muda escopo consome atenção sem retorno.
5. **Marque toda especulação sobre usuário, volume ou métrica como hipótese, com o teste que a confirma ou refuta.** Número inventado vira premissa de arquitetura e ninguém lembra de onde saiu.
6. **Grave a spec como conceito OKF em `docs/requisitos/<slug>.md`, `type: Requisitos`, `status: draft` até validação humana.** O formato garante que o agente seguinte encontre e cite a spec em vez de reconstruir o pedido de memória.
7. **Mudou o escopo depois do aceite? Atualize a spec e o critério na mesma edição do código.** Critério desatualizado passa a medir outra coisa e o teste verde deixa de significar entrega.

## Procedimento

1. **Extraia o problema em quatro linhas.** Sintoma observável, usuário afetado, trabalho que ele tenta concluir, custo de não fazer. Produza: bloco `# Problema` preenchido. Se o custo for desconhecido, escreva `desconhecido` e trate como hipótese.
2. **Separe o que já é solução.** Retire do texto as frases que nomeiam tela, tabela, biblioteca ou endpoint; elas ficam na conversa, não na spec. Produza: requisitos sem nome de tecnologia.
3. **Liste os não-objetivos com motivo.** Três a cinco itens que alguém razoavelmente esperaria e que ficam fora. Produza: bloco `# Não-objetivos`.
4. **Numere os requisitos (R1, R2, ...), um comportamento por linha, com dono.** Produza: tabela `# Requisitos`.
5. **Escreva o critério de aceite em dado/quando/então para cada requisito.** Um `quando` por critério, resultado com valor, contagem ou estado verificável. Produza: bloco `# Critérios de aceite`.
6. **Aplique o teste de falsificabilidade.** Para cada critério, responda "como esse critério falha?". Resposta vaga significa reescrever. Detalhe em `references/acceptance-criteria.md`.
7. **Marque as hipóteses e o teste de cada uma.** Usuário, volume, frequência, ganho esperado. Produza: tabela `# Hipóteses`.
8. **Formule no máximo 5 perguntas que mudam escopo.** Cada uma com opção padrão e o que muda se a resposta for outra. Produza: tabela `# Perguntas abertas`. Se a resposta padrão serve, não pergunte: registre a decisão.
9. **Grave a spec e colete a validação.** Arquivo em `docs/requisitos/<slug>.md` com frontmatter OKF, dono nomeado, `status: draft`. Só depois do aceite humano troque para `stable` e passe a tarefa ao playbook do `hardmode`.

## Anatomia da spec

| Seção | Conteúdo | Sinal de que está errada |
| :--- | :--- | :--- |
| Problema | Sintoma, usuário, trabalho, custo | Descreve a feature, não a dor |
| Não-objetivos | O que fica fora e por quê | Lista vazia ou "nada por enquanto" |
| Requisitos | R1..Rn, um comportamento cada, com dono | Requisito com duas frases e um "e" no meio |
| Critérios de aceite | Dado/quando/então por requisito | Adjetivo no lugar de valor |
| Hipóteses | Suposição, base, teste | Suposição escrita como fato |
| Perguntas abertas | Pergunta, padrão, impacto | Pergunta sem padrão |
| Mudanças de escopo | Data, o que mudou, critério afetado | Código mudou e a spec não |

A spec inteira cabe em uma página. Se passar de duas, o problema foi dividido errado.

## Como testar um critério de aceite

Pergunte: **como esse critério falha?** Se você não consegue descrever a execução que o reprova, o critério não existe.

Ruim:

> A busca deve ser rápida e intuitiva.

Bom:

> Dado o catálogo de seed com 50 mil itens, quando o usuário digita 3 caracteres, então os 20 primeiros resultados aparecem em até 300 ms no p95, medido em staging com o dataset de seed.

Ruim:

> A exportação precisa ser robusta com arquivos grandes.

Bom:

> Dado um CSV de 10 mil linhas, quando a gravação falha na linha 7.000, então o arquivo parcial é removido do disco e a resposta traz o número da linha que falhou.

### Anti-padrões

| Anti-padrão | Como aparece |
| :--- | :--- |
| PRD teatral | 8 páginas de contexto, nenhum critério executável |
| Solução disfarçada de requisito | "O usuário precisa de um botão de exportar em CSV" |
| Adjetivo como critério | rápido, intuitivo, robusto, simples, escalável |
| Requisito sem dono | ninguém responde quando o critério falha |
| Hipótese vestida de fato | "80% dos usuários vão usar isso" sem fonte |
| Critério que só o autor verifica | depende de acesso interno não descrito |

## Integração com o framework

- **`hardmode`**: `feature`, `refactoring` e `multi-phase-plan` consomem a spec aceita. Não repita o playbook aqui; a spec é a entrada, o playbook é o caminho.
- **`hardmode`, workflow `architect`**: decide estrutura depois que o requisito existe. Requirements não escolhe arquitetura, só o que precisa ser verdade no fim.
- **`okf-open-knowledge-format`**: define frontmatter, índices e `log.md`. Atualize `docs/index.md` e o log na mesma edição que cria ou muda a spec.
- **`software-design`**: quando o requisito cruza fronteira de módulo, o documento de design linka de volta para a spec e para o requisito de origem.

## Verificação

Antes de declarar a spec pronta:

- Todo critério responde "como falha?" com uma execução concreta.
- Nenhum critério usa adjetivo subjetivo. Rode `grep -niE 'rápid|intuitiv|robust|simples|amigáv|escaláv' docs/requisitos/<slug>.md` e justifique cada acerto.
- Todo não-objetivo tem motivo escrito.
- Toda hipótese tem teste de confirmação.
- Existem no máximo 5 perguntas abertas, todas com opção padrão.
- Dono preenchido e frontmatter com `type: Requisitos` e `status: draft`.

## Arquivos

| Arquivo | Uso |
| :--- | :--- |
| `templates/spec.md` | Esqueleto copiável da spec |
| `references/acceptance-criteria.md` | Teste de falsificabilidade com exemplos |
| `docs/requisitos/<slug>.md` | Destino da spec no projeto |
