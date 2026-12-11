# Arquitetura

- [Visão geral do v-mcp](./overview.md) - Estrutura de módulos, CLI stdio-only, precedência de diretório de skills e limites de fronteira.
- [Protocolo MCP e eras de handshake](./protocol-and-eras.md) - Extensão io.modelcontextprotocol/skills, ferramentas de fallback, shim de handshake legado e pin de mcp==2.3.0.
- [Catálogo e integridade](./catalog-and-integrity.md) - Carregamento imutável no startup, validação de frontmatter YAML/JSON, codificação skill:// e verificação SHA-256 por leitura.
