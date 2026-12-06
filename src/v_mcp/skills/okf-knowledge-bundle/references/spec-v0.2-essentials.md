# OKF v0.2 — o que o bundle precisa ter

Especificação oficial: `https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md`. É autocontida e curta; quando este resumo divergir, vale a spec. Versão corrente no momento em que este arquivo foi escrito: **0.2**.

## Conformidade (o teste real)

1. Todo `.md` que não seja `index.md` nem `log.md` tem frontmatter YAML parseável.
2. Todo frontmatter tem `type` não vazio.
3. `index.md` e `log.md`, quando existem, seguem a estrutura abaixo.

Consumidor **não pode** rejeitar bundle por: campo opcional ausente, `type` desconhecido, chave extra desconhecida, link quebrado, `index.md` faltando.

## Campos de frontmatter

| Campo | Obrigatório | Forma | Para que serve |
|---|---|---|---|
| `type` | sim | string curta | roteamento e apresentação |
| `title` | não | string | nome de exibição |
| `description` | não | uma frase | snippet de busca, índice |
| `resource` | não | URI | ativo subjacente ao conceito |
| `tags` | não | lista | categorização transversal |
| `sources` | não | lista de `{id, resource, title, author?, usage_count?, last_modified?}` | proveniência |
| `usage_window` | não | `{from, to}` | moldura dos `usage_count` |
| `generated` | não | `{by, at}` | quem escreveu e quando |
| `verified` | não | `{by, at}` ou lista | quem confirmou contra a fonte |
| `status` | não | `draft` / `stable` / `deprecated` | ciclo de vida (ausente = `stable`) |
| `stale_after` | não | instante ISO | quando o conteúdo vence |

Atribuição por claim: footnote no corpo com label igual ao `id` de `sources` — `[^ga4-schema]`. Label por chave, não por posição: agente reescreve documento e índice posicional passa a apontar para a fonte errada.

## Tempo e ator

- Todo timestamp: ISO 8601 com offset explícito (`2026-06-30T14:00:00Z`).
- `generated.by` / `verified[].by`: `<produtor>/<versão>` para agente (`reference_agent/gemini-2.5-pro`), `human:<id>` para pessoa.

## Confiança (derivada, não declarada)

- sem `verified` → **unverified**
- `verified` só com ator não-humano → **machine-confirmed**
- `verified` com `human:<id>` → **human-reviewed**

## Links

- Preferido: absoluto relativo ao bundle (`/tables/customers.md`) — estável quando o documento muda de pasta.
- Aceito: relativo comum (`./other.md`).
- Proibido: wiki-link (`[[...]]`) e `.mdx`.
- Link quebrado é tolerado: pode ser conhecimento ainda não escrito.

## Arquivos reservados

`index.md` — enumerar o diretório para disclosure progressivo:

```markdown
# Grupo

* [Título](/caminho/conceito.md) - descrição curta
* [Subpasta](/caminho/) - descrição curta
```

Sem frontmatter, **exceto** o `index.md` da raiz do bundle, que pode ter só `okf_version: "0.2"`.

`log.md` — histórico por data, mais recente primeiro:

```markdown
# Directory Update Log

## 2026-05-22
* **Update**: ...
* **Creation**: ...
```

## Versão

`okf_version` só na raiz. Minor = adição compatível; major = quebra. Consumidor que não entende a versão declarada deve tentar consumir mesmo assim.

## Cabeçalhos de corpo com sentido convencional

`# Schema` (colunas/campos do ativo), `# Examples` (exemplos em bloco de código), `# Computation` (só para Attested Computation). Não são obrigatórios; estrutura (títulos, listas, tabelas) ajuda agente e humano.
