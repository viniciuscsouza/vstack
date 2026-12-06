import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { after, before, test } from "node:test";

import { Client } from "@modelcontextprotocol/client";
import { SkillsClient } from "@modelcontextprotocol/client/ext/skills";
import { StdioClientTransport } from "@modelcontextprotocol/client/stdio";

const cli = new URL("../dist/cli.js", import.meta.url).pathname;
let client;

before(async () => {
  client = new Client({ name: "hardmode-tests", version: "0.0.0" });
  await client.connect(
    new StdioClientTransport({ command: process.execPath, args: [cli] }),
  );
});

after(async () => {
  await client?.close();
});

test("serves the full framework catalog through the extension", async () => {
  const skills = new SkillsClient(client);
  assert.equal(skills.supported, true);

  const { skills: entries } = await skills.list();
  assert.deepEqual(
    entries.map((entry) => entry.frontmatter.name).sort(),
    [
      "cli-design",
      "code-review",
      "frontend-design",
      "hardmode",
      "okf-knowledge-bundle",
      "requirements",
      "software-design",
    ],
  );

  const files = Object.fromEntries(entries.map((entry) => [entry.frontmatter.name, entry.resources.length]));
  assert.deepEqual(files, {
    "cli-design": 3,
    "code-review": 3,
    "frontend-design": 3,
    hardmode: 90,
    "okf-knowledge-bundle": 4,
    requirements: 3,
    "software-design": 3,
  });
});

test("every served file matches its published size and digest", async () => {
  const skills = new SkillsClient(client);
  const { skills: entries } = await skills.list();

  for (const entry of entries) {
    for (const resource of entry.resources) {
      const file = await skills.read(entry, resource.uri);
      assert.equal(file.verified, true, resource.uri);
      assert.equal(file.bytes.length, resource.size, resource.uri);
    }
  }
});

test("fallback tools expose the same catalog to tool-only hosts", async () => {
  const listed = await client.callTool({ name: "list_skills", arguments: {} });
  const catalog = JSON.parse(listed.content[0].text);
  assert.deepEqual(
    catalog.map((item) => item.name).sort(),
    [
      "cli-design",
      "code-review",
      "frontend-design",
      "hardmode",
      "okf-knowledge-bundle",
      "requirements",
      "software-design",
    ],
  );
  assert.equal(catalog.find((item) => item.name === "hardmode").files, 90);

  const skill = JSON.parse(
    (await client.callTool({ name: "read_skill", arguments: { name: "hardmode" } })).content[0]
      .text,
  );
  assert.match(skill.content, /^---\nname: hardmode\n/);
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
});

test("fallback tools refuse paths outside the catalog", async () => {
  for (const uri of [
    "skill://hardmode/../package.json",
    "skill://hardmode/missing.md",
    "skill://other/SKILL.md",
    "file:///etc/passwd",
  ]) {
    const result = await client.callTool({ name: "read_skill_file", arguments: { uri } });
    assert.equal(result.isError, true, uri);
  }

  const unknown = await client.callTool({ name: "read_skill", arguments: { name: "nope" } });
  assert.equal(unknown.isError, true);
});

test("cli answers --version and --help", () => {
  assert.equal(execFileSync(process.execPath, [cli, "--version"], { encoding: "utf8" }).trim(), "0.2.0");
  assert.match(execFileSync(process.execPath, [cli, "--help"], { encoding: "utf8" }), /--skills-dir/);
});

test("vendored hardmode passes its own validator", { skip: process.platform === "win32" }, () => {
  const output = execFileSync(
    "bash",
    [new URL("../skills/hardmode/scripts/validate-hardmode.sh", import.meta.url).pathname],
    { encoding: "utf8" },
  );
  assert.match(output, /OK: hardmode válido/);
});
