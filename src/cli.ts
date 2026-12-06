#!/usr/bin/env node
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

import { StdioServerTransport } from "@modelcontextprotocol/server/stdio";

import { createServer, VERSION } from "./server.js";

const { values } = parseArgs({
  options: {
    "skills-dir": { type: "string" },
    version: { type: "boolean", short: "v" },
    help: { type: "boolean", short: "h" },
  },
});

if (values.help) {
  console.log(`hardmode-mcp ${VERSION}

Uso: hardmode-mcp [--skills-dir <pasta>]

Serve as skills do framework hardmode por stdio (MCP).
--skills-dir  pasta com as skills (padrão: <pacote>/skills)
-v, --version mostra a versão
-h, --help    mostra esta ajuda`);
  process.exit(0);
}

if (values.version) {
  console.log(VERSION);
  process.exit(0);
}

const skillsDir =
  values["skills-dir"] ??
  process.env.HARDMODE_SKILLS_DIR ??
  fileURLToPath(new URL("../skills", import.meta.url));

const { mcp } = await createServer(skillsDir);
await mcp.connect(new StdioServerTransport());

for (const signal of ["SIGINT", "SIGTERM"] as const) {
  process.on(signal, () => {
    void mcp.close().finally(() => process.exit(0));
  });
}
