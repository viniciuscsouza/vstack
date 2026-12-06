---
name: okf-knowledge-bundle
description: "Author and validate OKF knowledge bundles (LLM wikis)."
version: 1.0.0
author: Vinicius Costa
license: MIT
metadata:
  tags: "okf, documentation, knowledge-format, llm-wiki, agents-md"
  related_skills: "github, technical-explainer"
---

# OKF — bundle de conhecimento para agentes

## When to Use

Pedido de documentação que vai ser **lida por agente**: "cria um docs/ em OKF", "usa como LLM wiki", "monta uma base de conhecimento do projeto", "registra o que discutimos em docs/". Também ao dar manutenção num bundle existente (novo conceito, revisão, validação de conformidade).

OKF (Open Knowledge Format, Google, v0.2) não é só markdown solto: é markdown com frontmatter cujo único campo obrigatório é `type`, mais dois nomes de arquivo reservados (`index.md`, `log.md`) e links relativos ao bundle. A spec inteira está em `references/spec-v0.2-essentials.md`; ela é curta e autocontida — leia antes de escrever se o pedido envolver campos de proveniência, confiança ou ciclo de vida.

## Regras duras

Conformidade se resume a três coisas. Quebrar qualquer uma invalida o bundle:

1. **Todo `.md` que não seja `index.md` nem `log.md` abre com frontmatter YAML e tem `type` não vazio.** Um README extra, um rascunho, uma spec colada dentro da pasta: todos precisam de frontmatter, ou não entram no bundle.
2. **`index.md` só tem frontmatter na raiz do bundle, e só com `okf_version`.** Índice de subpasta sem frontmatter. Isso é a violação mais fácil de cometer ao gerar índices automaticamente.
3. **`log.md` é lista por data `YYYY-MM-DD`, mais recente primeiro**, com entradas em prosa; o verbo em negrito (`**Creation**`, `**Update**`, `**Deprecation**`) é convenção.

Consumidor é permissivo por especificação: campo desconhecido, `type` desconhecido, link quebrado e `index.md` ausente **não** invalidam nada. Não gaste tempo tornando o bundle hermético; gaste no conteúdo.

## Estrutura

```
docs/
  index.md              # raiz: frontmatter só com okf_version
  log.md
  index.md por subpasta # sem frontmatter
  <grupo>/<conceito>.md
```

Um conceito por arquivo, nome de arquivo descrevendo o assunto (`formatos.md`, `import-export.md`), nunca por data ou por sessão. Agrupar por assunto (`projeto/`, `pesquisa/`) e manter o índice de cada grupo listando título + uma linha de descrição.

## Frontmatter

Obrigatório: `type`. Recomendado: `title`, `description`, `tags`, `status` (`draft`/`stable`/`deprecated`). Proveniência: `sources[]` com `id`, `resource`, `title` — e no corpo a atribuição por footnote cujo **label é o `id`** (`[^scryfall-api]`), nunca índice posicional. Confiança: `generated: {by, at}` e `verified: [{by, at}]`. Tempo: ISO 8601 com offset explícito (`2026-11-14T13:50:10Z`). Ator: `<produtor>/<versão>` para agente, `human:<id>` para pessoa.

Use `templates/concept.md` como ponto de partida. A tabela completa de campos, os tiers de confiança e as regras de link estão em `references/spec-v0.2-essentials.md`.

## Procedimento

1. **Antes de escrever, liste os conceitos.** Cinco a doze arquivos com título e uma frase cada; mostrar a lista ao usuário quando o material for grande, para ele cortar antes de virar texto. Documento que ninguém pediu é custo, não cobertura.
2. **Um conceito por assunto, não por conversa.** "Formatos e regras" é conceito; "o que falamos em 14/11" não é. O histórico vai para `log.md`, em uma linha.
3. **Número medido entra com data e fonte.** Toda afirmação quantitativa ganha entrada em `sources` e footnote no corpo; toda medida ganha a data em que foi feita, no próprio texto. Sem isso o dado apodrece sem avisar.
4. **Marque o que não foi verificado.** Se o dado veio de memória, doc de terceiro não aberta ou estimativa, escreva `não verificado` no documento. Preço, versão e limite de API mudam — fingir precisão é pior que declarar a lacuna.
5. **Links em caminho absoluto relativo ao bundle** (`/projeto/formatos.md`). Wiki-link (`[[...]]`) e `.mdx` estão fora do formato.
6. **Atualize `index.md` do grupo e `log.md`** na mesma edição em que cria, move ou remove conceito. Índice desatualizado faz o agente consumidor parar de descobrir o que existe.
7. **Novo documento entra como `status: draft`.** Só vira `stable` quando o usuário validou o conteúdo; `deprecated` quando o assunto morreu, mantendo o arquivo para não quebrar link.
8. **Rodar a checagem** antes de dizer que está pronto: `scripts/check-bundle.sh docs`. Ela cobre as três regras duras e os links proibidos.

## AGENTS.md pareado

Quando o bundle vive num repositório com agente de IA, o par é `AGENTS.md` (regras de trabalho) + `docs/` (conhecimento). No `AGENTS.md`, escreva: onde fica o bundle, as três regras duras em forma de checklist, o comando de verificação, a convenção de idioma (docs em PT-BR, código em inglês), a regra de nunca inventar número, e o que **não** fazer (não criar segundo padrão de documentação, não colar payload de API em `docs/`). Repetir a spec dentro do `AGENTS.md` é desperdício: aponte para o arquivo do bundle.

## Skills vendorizadas

Vendoring de skill dentro do repo do projeto (padrão: `skills/<nome>/` com `VENDOR.md` de origem, commit e licença) é operação de repositório: o passo a passo — sparse checkout da subpasta, checagem de licença, identidade do git — está no skill `github`, na referência de gerenciamento de repositório.

Duas armadilhas ao vendorizar a skill de OKF:

- O pacote `okf-knowledge-format` do ecossistema é um **stub**: delega detalhes ao CLI `living-docs` e embarca a spec **v0.1**. Sem o CLI ele não ensina o formato. Vendorize a spec corrente junto (Google Cloud Platform, `knowledge-catalog/okf/SPEC.md`) e diga no `VENDOR.md` qual das duas vale.
- Material vendorizado **não entra em `docs/`** sem frontmatter: um `SPEC.md` colado lá quebra a regra 1. Deixe em `skills/` ou `references/` e, se precisar referenciar do bundle, faça um conceito que linka para fora.

## Pitfalls

- **Índice gerado por script ganha frontmatter sozinho.** Se o gerador copia o cabeçalho do conceito, todo `index.md` de subpasta passa a violar a regra 2. Gere índice sem frontmatter.
- **`type` genérico demais** (`Documento`, `Nota`) derruba o valor do formato: o consumidor roteia por `type`. Prefira rótulos de domínio (`Requisitos`, `Arquitetura proposta`, `Decisões pendentes`, `Pesquisa`).
- **Link relativo dentro de subpasta** quebra quando o conceito muda de pasta; por isso o formato prefere `/grupo/conceito.md`.
- **Medida sem data** é a forma mais silenciosa de mentir: preço de hospedagem, contagem de cartas e limite de API mudam toda semana.
- **Traduzir o nome do campo** (`type` → `tipo`) quebra qualquer consumidor. Chaves ficam em inglês; o corpo fica no idioma do usuário.
- **Documento que só repete a spec** ocupa o bundle sem informar. Conceito carrega decisão, medição ou procedimento do projeto — o resto é link.

## Verificação

```bash
bash scripts/check-bundle.sh docs
```

Saída vazia de erros + contagem de conceitos coerente com o `index.md` = pronto para entregar. Se o bundle estiver em outro caminho, passe como argumento.
