---
name: auditoria-de-contexto
description: "Audita todo o texto não estruturado voltado para agentes em um repositório, converte regra verificável em código executável, tipo, lint ou teste e poda por ablação cega o que não prova valor. Wrapper fino sobre hardmode/workflows/no-prose.md. Use quando quiser reduzir ruído de contexto ou transformar convenções em garantias automatizadas."
version: 1.0.0
author: Vinicius Costa
license: MIT
metadata:
  tags: "auditoria, contexto, no-prose, ablacao"
  related_skills: "hardmode"
---

# Auditoria de contexto

Esta skill não repete o procedimento. O procedimento canônico mora em `hardmode/workflows/no-prose.md`, com o desenho da avaliação em `hardmode/playbooks/eval.md`. Carregue `hardmode` primeiro e leia esses dois arquivos inteiros, resolvendo os caminhos contra a raiz da skill `hardmode`.

## Quando usar

- Instruções de agente cresceram por acúmulo e ninguém sabe qual regra ainda morde.
- A mesma instrução foi repetida pela segunda vez, caso de virar lint, tipo, teste ou script.
- Há texto voltado a agentes em vários lugares (`AGENTS.md`, skills, regras de editor, docs de arquitetura) e eles se contradizem ou se repetem.

## Regras duras

- **O canônico é o no-prose.** Se esta skill e `hardmode/workflows/no-prose.md` divergirem, vale o no-prose. As salvaguardas abaixo são as dele, repetidas aqui porque são as que uma cópia já perdeu uma vez.
- **Nunca delete regra operacional ou de segurança por esboço especulativo.** Regra que impede quebra, vazamento ou ação irreversível fica, mesmo quando a ablação não consegue medi-la barato.
- **Pare quando nada sobrar para podar.** Se a classificação concluir que nenhuma prosa além do executável sobrevive, reporte isso e pare. Não force uma fase de ablação sem candidato.
- **Converta antes de deletar.** Regra verificável vira código executável, tipo, lint, teste ou CI antes de a frase sair. Deletar sem substituto só vale para texto que a ablação aprovou.

## Procedimento

1. **Inventarie e meça.** Liste todo texto voltado a agentes no repositório e registre o tamanho em bytes de cada arquivo, como manda o inventário do no-prose.
2. **Classifique cada regra** nas categorias do no-prose: verificável por máquina, julgamento para humano, ou contexto datado.
3. **Converta o verificável.** Cada regra da primeira categoria vira um check executável nomeado, com o arquivo e o comando que a prova.
4. **Meça o resto por ablação cega**, com réplicas e juiz independentes conforme `hardmode/playbooks/eval.md`. Sem medição, não há poda de regra de julgamento.
5. **Pode só o aprovado.** Se uma regra podada era operacional ou de segurança, ela volta, inteira.

## Verificação

- A suíte de testes e os lints do repositório passam depois da conversão, não antes.
- Nenhuma regra operacional ou de segurança foi removida sem substituto executável ou aprovação explícita do operador.
- O relatório final lista, por arquivo: bytes antes e depois, regras convertidas (com o check que as prova) e regras podadas (com a evidência da ablação).

## Arquivos

Nenhum arquivo auxiliar. Todo o método está em `hardmode/workflows/no-prose.md` e `hardmode/playbooks/eval.md`.
