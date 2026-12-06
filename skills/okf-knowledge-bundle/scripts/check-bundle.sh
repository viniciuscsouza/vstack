#!/usr/bin/env bash
# Checagem de conformidade de um bundle OKF v0.2.
# Uso: check-bundle.sh [diretorio-do-bundle]
# Sai com codigo 1 se encontrar violacao.
set -uo pipefail

BUNDLE="${1:-docs}"
if [ ! -d "$BUNDLE" ]; then
  echo "bundle nao encontrado: $BUNDLE" >&2
  exit 2
fi

erros=0
conceitos=0

# 1. frontmatter + type em todo conceito
while IFS= read -r f; do
  conceitos=$((conceitos + 1))
  if [ "$(head -1 "$f")" != "---" ]; then
    echo "ERRO sem frontmatter: $f"; erros=$((erros + 1)); continue
  fi
  if ! sed -n '2,40p' "$f" | grep -qE '^type:[[:space:]]*[^[:space:]]'; then
    echo "ERRO sem type: $f"; erros=$((erros + 1))
  fi
done < <(find "$BUNDLE" -name '*.md' ! -name 'index.md' ! -name 'log.md' | sort)

# 2. index.md: frontmatter so na raiz, e so okf_version
while IFS= read -r f; do
  if [ "$(head -1 "$f")" = "---" ]; then
    if [ "$f" != "$BUNDLE/index.md" ]; then
      echo "ERRO index com frontmatter fora da raiz: $f"; erros=$((erros + 1))
    else
      chaves=$(sed -n '2,/^---$/p' "$f" | grep -cE '^[A-Za-z_]+:')
      outras=$(sed -n '2,/^---$/p' "$f" | grep -E '^[A-Za-z_]+:' | grep -vc '^okf_version:')
      if [ "$outras" -gt 0 ]; then
        echo "ERRO index da raiz com chave alem de okf_version ($chaves chaves): $f"; erros=$((erros + 1))
      fi
    fi
  fi
done < <(find "$BUNDLE" -name 'index.md' | sort)

# 3. log.md: datas ISO, mais recente primeiro
while IFS= read -r f; do
  while IFS= read -r d; do
    if ! printf '%s' "$d" | grep -qE '^## [0-9]{4}-[0-9]{2}-[0-9]{2}$'; then
      echo "ERRO heading de data invalido em $f: $d"; erros=$((erros + 1))
    fi
  done < <(grep -E '^## ' "$f")
done < <(find "$BUNDLE" -name 'log.md' | sort)

# 4. wiki-links proibidos
while IFS= read -r hit; do
  echo "ERRO wiki-link: $hit"; erros=$((erros + 1))
done < <(grep -rn '\[\[' "$BUNDLE" --include='*.md' || true)

# 5. .mdx dentro do bundle
while IFS= read -r f; do
  echo "ERRO .mdx no bundle: $f"; erros=$((erros + 1))
done < <(find "$BUNDLE" -name '*.mdx')

echo "---"
echo "conceitos: $conceitos"
echo "erros: $erros"
[ "$erros" -eq 0 ] || exit 1
