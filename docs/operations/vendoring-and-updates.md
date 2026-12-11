---
type: Playbook
title: Vendorização e atualizações
description: Procedimentos para atualizar skills vendorizadas, adicionar skills ao catálogo e subir a versão de mcp.
tags: [operations, vendoring, manifest, mcp, updates]
status: stable
generated: { by: "antigravity/agent", at: "2026-12-11T01:18:23Z" }
sources:
  - id: vendor-doc
    resource: "vstack repo: VENDOR.md"
    title: Registro e procedimentos de atualização de material vendorizado
  - id: manifest-script
    resource: "vstack repo: scripts/skills_manifest.py"
    title: Gerador do manifesto dourado SHA-256
  - id: vendor-sdk-script
    resource: "vstack repo: scripts/vendor_skills_modules.py"
    title: Script de cópia dos módulos do python-sdk
  - id: vendor-attribution
    resource: "vstack repo: src/v_mcp/_vendor/ATTRIBUTION.md"
    title: Política de re-vendorização de _vendor/
---

# Vendorização e atualizações

## Atualizar uma skill vendorizada

### `hardmode`

1. Copie a pasta `hardmode/` de um checkout do `pstack` sobre `src/v_mcp/skills/hardmode/` sem edições manuais.[^vendor-doc]
2. Atualize o hash do commit e observações em `VENDOR.md`.[^vendor-doc]
3. Execute `bash src/v_mcp/skills/hardmode/scripts/validate-hardmode.sh`, regenere o manifesto se houver alteração intencional e rode `uv run pytest` e `(cd harness && npm test)`.[^vendor-doc]

### `okf-open-knowledge-format`

1. Copie `skills/okf-open-knowledge-format/` de um checkout de `fabricioctelles/skills` sobre `src/v_mcp/skills/okf-open-knowledge-format/`.[^vendor-doc]
2. No `SKILL.md`, garanta que todo valor em `metadata` seja string (incluindo `date` cotada e chaves `upstream_*` achatadas).[^vendor-doc]
3. Confira `LICENSES/Apache-2.0.txt` e registre o novo commit em `VENDOR.md`.[^vendor-doc]
4. Regenere o manifesto e execute a suíte completa.[^vendor-doc]

## Adicionar ou alterar skill publicada em `src/v_mcp/skills/`

1. Garanta pasta e `name` do frontmatter idênticos (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), `description` não vazia e frontmatter compatível com JSON. Registre a licença da origem em `VENDOR.md` antes de publicar; ver o registro do `plano-alinhado` como exemplo.
2. Commite a skill. As contagens esperadas derivam do manifesto dourado nos testes Python e no harness, então não há literais para atualizar em quatro arquivos. Se a skill também vive em `.agents/skills/`, a igualdade byte a byte com a cópia publicada é cobrada por `tests/test_local_skills_sync.py`.
3. Regenere o manifesto dourado a partir do commit pretendido:[^manifest-script]

```bash
uv run python scripts/skills_manifest.py --rev HEAD --prefix src/v_mcp/skills --out tests/fixtures/skills-manifest.json
```

Antes do commit, `--worktree` no lugar de `--rev` gera o manifesto da árvore em disco, com `source_rev` sufixado em `-worktree` para deixar o estado não commitado explícito.

4. Registre origem e licença em `VENDOR.md` (e `LICENSES/` para material de terceiro), atualize [Skills publicadas](../catalog/published-skills.md) e `docs/log.md`.

## Atualizar o pin de `mcp==2.3.0`

1. Faça checkout da revisão alvo de `modelcontextprotocol/python-sdk` e atualize `REV` em `scripts/vendor_skills_modules.py`.[^vendor-sdk-script]
2. Execute o script para re-copiar `shared_skills.py` e `server_skills.py`. O script confere se o HEAD do checkout é a revisão travada e recusa copiar de outra revisão:[^vendor-sdk-script]

```bash
uv run python scripts/vendor_skills_modules.py /caminho/para/python-sdk
```

3. Atualize `src/v_mcp/_vendor/ATTRIBUTION.md` e `VENDOR.md`.[^vendor-attribution]
4. Verifique se `_advertise_legacy_extensions` em `src/v_mcp/server.py` continua necessário no handshake legado e rode `uv run pytest` junto ao harness TypeScript.

## Documentos relacionados

- Veja [Verificação e testes](./verification-and-testing.md) para os comandos completos de validação.
- Veja [Protocolo MCP e eras de handshake](../architecture/protocol-and-eras.md) e [Skills publicadas](../catalog/published-skills.md).

[^vendor-doc]: Registro e procedimentos de atualização de material vendorizado
[^manifest-script]: Gerador do manifesto dourado SHA-256
[^vendor-sdk-script]: Script de cópia dos módulos do python-sdk
[^vendor-attribution]: Política de re-vendorização de _vendor/
