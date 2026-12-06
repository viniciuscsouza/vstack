import { McpServer } from "@modelcontextprotocol/server";
import type { SkillCatalog } from "@modelcontextprotocol/server/ext/skills";
import {
  loadSkills,
  nodeSkillFiles,
} from "@modelcontextprotocol/server/ext/skills/node";
import { z } from "zod";

export const VERSION = "0.2.0";

const INSTRUCTIONS = `\
Este servidor publica as skills do framework de engenharia hardmode.

Descubra as skills com \`skills/list\` e leia cada arquivo com \`resources/read\`.
Carregue \`hardmode\` antes de qualquer tarefa de engenharia: ela é o motor de
processo. \`requirements\` transforma pedido vago em spec verificável antes do
código. \`software-design\` registra decisão de arquitetura e ADR.
\`frontend-design\` e \`cli-design\` cobrem a superfície de UI e de linha de
comando. \`code-review\` revisa o diff antes do merge.
\`okf-knowledge-bundle\` mantém a wiki do projeto.

Em clientes que só expõem ferramentas, use \`list_skills\`, \`read_skill\` e
\`read_skill_file\` como fallback equivalente. Leia o \`SKILL.md\` inteiro antes de
seguir uma skill e trate os arquivos auxiliares como parte dela: os caminhos
relativos no texto resolvem contra a raiz da skill.

Nada aqui é executado no servidor. Scripts publicados por uma skill são
referência: copie para o projeto, revise e rode no ambiente do projeto.`;

function skillPath(uri: string): string {
  const rest = decodeURIComponent(uri.replace(/^skill:\/\//, ""));
  return rest.endsWith("/SKILL.md") ? rest.slice(0, -"/SKILL.md".length) : rest;
}

function textResult(value: unknown) {
  return {
    content: [
      { type: "text" as const, text: JSON.stringify(value, null, 2) },
    ],
  };
}

export async function createServer(skillsDir: string) {
  const mcp = new McpServer(
    { name: "hardmode", version: VERSION },
    { instructions: INSTRUCTIONS },
  );

  const catalog: SkillCatalog = await loadSkills(skillsDir, {
    onWarning: (warning) => console.error(`[hardmode] ${warning.path}: ${warning.message}`),
  });
  catalog.attach(mcp);

  const files = nodeSkillFiles(skillsDir);

  mcp.registerTool(
    "list_skills",
    {
      description: "Lista as skills do framework, com nome, descrição e URI do SKILL.md.",
      inputSchema: z.object({}),
      annotations: { readOnlyHint: true },
    },
    async () =>
      textResult(
        catalog.entries.map((entry) => ({
          name: entry.frontmatter.name,
          description: entry.frontmatter.description,
          uri: entry.uri,
          files: Array.isArray(entry.resources) ? entry.resources.length : "dynamic",
        })),
      ),
  );

  mcp.registerTool(
    "read_skill",
    {
      description: "Lê o SKILL.md de uma skill pelo nome e devolve o manifesto dos arquivos.",
      inputSchema: z.object({ name: z.string().describe("Nome da skill, como em list_skills") }),
      annotations: { readOnlyHint: true },
    },
    async ({ name }) => {
      const entry = catalog.entries.find((item) => item.frontmatter.name === name);
      if (!entry) throw new Error(`Skill não encontrada: ${name}`);

      const path = skillPath(entry.uri);
      const body = new TextDecoder().decode(await files.read(`${path}/SKILL.md`));
      const manifest = Array.isArray(entry.resources)
        ? entry.resources.map((resource) => ({
            uri: resource.uri,
            size: resource.size,
            digest: resource.digest,
          }))
        : [];

      return textResult({
        name: entry.frontmatter.name,
        description: entry.frontmatter.description,
        uri: entry.uri,
        content: body,
        files: manifest,
      });
    },
  );

  mcp.registerTool(
    "read_skill_file",
    {
      description: "Lê um arquivo de apoio de uma skill pelo URI devolvido por list_skills.",
      inputSchema: z.object({ uri: z.string().describe("URI skill:// de um arquivo listado") }),
      annotations: { readOnlyHint: true },
    },
    async ({ uri }) => {
      const entry = catalog.entries.find((item) => {
        if (!Array.isArray(item.resources)) return false;
        return item.resources.some((resource) => resource.uri === uri);
      });
      if (!entry) throw new Error(`Arquivo não publicado por este servidor: ${uri}`);

      const prefix = entry.uri.slice(0, -"SKILL.md".length);
      const relative = `${skillPath(entry.uri)}/${decodeURIComponent(uri.slice(prefix.length))}`;
      const body = new TextDecoder().decode(await files.read(relative));
      return textResult({ uri, skill: entry.frontmatter.name, content: body });
    },
  );

  return { mcp, catalog };
}
