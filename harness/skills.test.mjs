import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { after, before, describe, test } from "node:test";

import { Client } from "@modelcontextprotocol/client";
import { SkillsClient } from "@modelcontextprotocol/client/ext/skills";
import { StdioClientTransport } from "@modelcontextprotocol/client/stdio";

const EXPECTED = {
  "cli-design": 3,
  "code-review": 3,
  "context-audit": 8,
  "frontend-design": 3,
  hardmode: 90,
  "okf-open-knowledge-format": 7,
  requirements: 3,
  setup: 2,
  "software-design": 3,
};
const TOTAL_FILES = 122;
const REPO = new URL("..", import.meta.url).pathname;

/** How to start the server: `V_MCP_BIN` (a path) or `uv run v-mcp` from the repo. */
function transport(env = {}) {
  const bin = process.env.V_MCP_BIN;
  return new StdioClientTransport(
    bin
      ? { command: bin, args: [], cwd: REPO, env: { ...process.env, ...env } }
      : { command: "uv", args: ["run", "--quiet", "v-mcp"], cwd: REPO, env: { ...process.env, ...env } },
  );
}

/**
 * Both eras are exercised: the legacy handshake is what current hosts speak,
 * and the modern `server/discover` path is the spec's 2026-07-28 surface.
 * `v-mcp` advertises the Skills extension on both.
 */
async function connect(mode) {
  const client = new Client(
    { name: "v-mcp-harness", version: "0.0.0" },
    mode === "legacy" ? {} : { versionNegotiation: { mode } },
  );
  await client.connect(transport());
  return client;
}

describe("official client, modern era (server/discover)", () => {
  let client;
  let skills;

  before(async () => {
    client = await connect({ pin: "2026-07-28" });
    skills = new SkillsClient(client);
  });

  after(async () => {
    await client?.close();
  });

  test("server declares the Skills extension and directoryRead", () => {
    assert.equal(skills.supported, true);
    assert.equal(skills.directoryRead, true);
    assert.equal(client.getServerVersion().name, "v-mcp");
    assert.equal(client.getServerVersion().version, "0.4.0");
  });

  test("lists the nine skills with the published file counts", async () => {
    const listed = await skills.list();
    const counts = Object.fromEntries(
      listed.skills.map((entry) => [entry.frontmatter.name, entry.resources.length]),
    );
    assert.deepEqual(counts, EXPECTED);
    assert.equal(
      listed.skills.reduce((total, entry) => total + entry.resources.length, 0),
      TOTAL_FILES,
    );
  });

  test("skills/get returns the same entry the listing published", async () => {
    const { skills: listed } = await skills.list();
    for (const entry of listed) {
      const { skill } = await skills.get(entry.uri);
      assert.equal(skill.uri, entry.uri);
      assert.deepEqual(skill.frontmatter, entry.frontmatter);
      assert.equal(skill.resources.length, entry.resources.length);
    }
  });

  test("every one of the 122 files reads back verified", async () => {
    const { skills: listed } = await skills.list();
    let checked = 0;
    for (const entry of listed) {
      for (const resource of entry.resources) {
        const file = await skills.read(entry, resource.uri);
        assert.equal(file.verified, true, resource.uri);
        assert.equal(file.bytes.length, resource.size, resource.uri);
        checked += 1;
      }
    }
    assert.equal(checked, TOTAL_FILES);
  });

  test("serves the setup template with both skill names the rule demands", async () => {
    const { skills: listed } = await skills.list();
    const names = listed.map((entry) => entry.frontmatter.name);
    assert.equal(names.includes("okf-knowledge-bundle"), false);
    assert.ok(names.includes("okf-open-knowledge-format"), names.join(","));
    assert.ok(names.includes("setup"), names.join(","));

    const setup = listed.find((entry) => entry.frontmatter.name === "setup");
    const file = await skills.read(setup, "skill://setup/templates/AGENTS.md");
    assert.equal(file.verified, true);
    assert.match(file.text, /vstack:hardmode/);
    assert.match(file.text, /vstack:okf-open-knowledge-format/);
  });

  test("resources/directory/read lists the children of a skill folder", async () => {
    const root = client.getServerCapabilities();
    assert.equal(root.extensions["io.modelcontextprotocol/skills"].directoryRead, true);

    const top = await skills.readDirectory("skill://hardmode");
    assert.ok(top.resources.some((item) => item.uri === "skill://hardmode/SKILL.md"));
    assert.ok(
      top.resources.some(
        (item) => item.uri === "skill://hardmode/playbooks" && item.mimeType === "inode/directory",
      ),
    );
    assert.ok(top.resources.every((item) => item.uri.startsWith("skill://hardmode/")));

    const playbooks = await skills.readDirectory("skill://hardmode/playbooks");
    assert.ok(playbooks.resources.length > 0);
    assert.ok(playbooks.resources.every((item) => item.uri.startsWith("skill://hardmode/playbooks/")));

    await assert.rejects(() => skills.readDirectory("skill://nope"));
    await assert.rejects(() => skills.readDirectory("skill://hardmode/scripts/validate-hardmode.sh"));
  });
});

describe("official client, legacy era (default handshake)", () => {
  let client;

  before(async () => {
    client = await connect("legacy");
  });

  after(async () => {
    await client?.close();
  });

  test("the extension is advertised on the default handshake and lists the catalog", async () => {
    const skills = new SkillsClient(client);
    assert.equal(skills.supported, true);
    assert.equal(skills.directoryRead, true);

    const { skills: entries } = await skills.list();
    assert.deepEqual(
      Object.fromEntries(entries.map((entry) => [entry.frontmatter.name, entry.resources.length])),
      EXPECTED,
    );

    let checked = 0;
    for (const entry of entries) {
      for (const resource of entry.resources) {
        const file = await skills.read(entry, resource.uri);
        assert.equal(file.verified, true, resource.uri);
        checked += 1;
      }
    }
    assert.equal(checked, TOTAL_FILES);
  });

  test("fallback tools read the same bytes and refuse paths outside the catalog", async () => {
    const skill = JSON.parse(
      (await client.callTool({ name: "read_skill", arguments: { name: "hardmode" } })).content[0].text,
    );
    assert.match(skill.content, /^---\nname: hardmode\n/);
    assert.equal(skill.files.length, 90);
    assert.ok(skill.files.some((file) => file.uri === "skill://hardmode/worker.md"));

    const worker = JSON.parse(
      (
        await client.callTool({
          name: "read_skill_file",
          arguments: { uri: "skill://hardmode/worker.md" },
        })
      ).content[0].text,
    );
    assert.match(worker.content, /worker/i);
    assert.equal(worker.skill, "hardmode");

    for (const uri of [
      "skill://hardmode/../package.json",
      "skill://hardmode/missing.md",
      "skill://hardmode/playbooks",
      "skill://other/SKILL.md",
      "file:///etc/passwd",
      "../skills/hardmode/SKILL.md",
    ]) {
      const result = await client.callTool({ name: "read_skill_file", arguments: { uri } });
      assert.equal(result.isError, true, uri);
    }

    for (const name of ["nope", "", "../hardmode", "HARDMODE"]) {
      const result = await client.callTool({ name: "read_skill", arguments: { name } });
      assert.equal(result.isError, true, name);
    }
  });
});

test("the installed console script reports its version", () => {
  const output = process.env.V_MCP_BIN
    ? execFileSync(process.env.V_MCP_BIN, ["--version"], { encoding: "utf8" })
    : execFileSync("uv", ["run", "--quiet", "v-mcp", "--version"], { cwd: REPO, encoding: "utf8" });
  assert.equal(output.trim(), "0.4.0");
});
