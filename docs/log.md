# Log de atualizações

## 2026-12-11
- **Ressincronização e endurecimento**: suíte estava vermelha por contadores 8/114 contra 10/117 em disco. A `auditoria-de-contexto` virou wrapper fino sobre `hardmode/workflows/no-prose.md`, e o manifesto foi regenerado como fonte única das contagens para testes e harness. Entraram CI com gate contra o wheel instalado, ruff/mypy com escopo fora dos vendorizados, logging em stderr e mapping de erros de leitura para erro de tool/MCP, contrato JSON estrito do frontmatter, leitura com teto de tamanho e teste de igualdade entre `.agents/skills/` e `src/v_mcp/skills/`.
- **Licença do plano-alinhado**: mantenedor definiu MIT em 2026-12-11. A skill voltou ao catálogo publicado com `license: MIT` no frontmatter e registro completo em `VENDOR.md`; o `LICENSE` do repo passou a citá-la.
- **Inicialização**: Criado o knowledge base OKF v0.3 em `docs/` com índices, arquitetura (`overview`, `protocol-and-eras`, `catalog-and-integrity`), catálogo (`published-skills`, `local-agent-skills`) e playbooks operacionais (`verification-and-testing`, `vendoring-and-updates`).
