#!/usr/bin/env node
// =============================================================================
// scripts/generate_design_tokens.mjs — build and check the site's design tokens
// =============================================================================
// The repo's entry point to `zer0-design`, the CLI of the zer0-mistakes design
// kit. zer0.design.json states the site's theme in the kit's terms: the skin,
// the modes, and BASH's own tokens (design/bash.tokens.json). The CLI builds
// what the site adds on top of the skin into the stamped stylesheet named in
// `outputs.css`. Never edit that file; change the token source and build again.
// Background and the full contract: docs/design-tokens.md.
//
//   node scripts/generate_design_tokens.mjs           zer0-design build
//   node scripts/generate_design_tokens.mjs --check   exit 1 on any of:
//       zer0-design build --check                the stylesheet is out of date
//       zer0-design check <dir> --literals <dir> a stamped file was edited, the
//                                                skin lost its text contrast, or
//                                                a stylesheet holds a hex colour
//       and four checks only this site can make: the file holds none of the
//       theme's tokens, the design layer imports it first, every token a
//       stylesheet or template reads is declared, and the logo palette agrees
//       with _config.yml and assets/brand/color_scheme
//
// The kit is not on npm yet. Set ZER0_DESIGN_CLI to the `zer0-design.mjs` of a
// zer0-mistakes checkout that has packages/cli; the script exits 2 with the
// command to run when it is missing or too old to build a site's changes only.
//
// No dependencies beyond Node 20 and the kit.
// =============================================================================
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { basename, dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const CONFIG = join(ROOT, "zer0.design.json");
// The token group that is BASH's own: `bash.band.start` is `--zer0-bash-band-start`.
const OWN_GROUP = "bash";
// The stylesheet the theme loads through its `user_overrides` hook. It has to
// import the generated file, or the tokens never reach a page.
const LOADER = "assets/css/user-overrides.css";
// Where a stylesheet or a template may read the site's tokens.
const READERS = ["assets/css", "_layouts", "_includes"];
// The other records of the logo palette. `bash.logo.*` has to agree with them.
const LOGO_RECORDS = { config: "_config.yml", mirror: "assets/brand/color_scheme" };

const rel = (file) => relative(ROOT, file);
const quit = (code, ...lines) => {
  console.error(lines.join("\n"));
  process.exit(code);
};

function kit() {
  const cli = process.env.ZER0_DESIGN_CLI;
  const howTo = [
    "The zer0-mistakes design kit is not on npm yet. Point ZER0_DESIGN_CLI at the CLI",
    "in a zer0-mistakes checkout that has packages/cli and packages/tokens, then run this again:",
    "  export ZER0_DESIGN_CLI=/path/to/zer0-mistakes/packages/cli/zer0-design.mjs",
  ];
  if (!cli) quit(2, "design tokens: ZER0_DESIGN_CLI is not set.", ...howTo);
  if (!existsSync(cli) || !statSync(cli).isFile()) {
    quit(2, `design tokens: ZER0_DESIGN_CLI points at ${cli}, which is not a file.`, ...howTo);
  }
  // A kit from before `emit: "changes"` ignores that key and writes the whole
  // token set over the stylesheet. Its help text is how to tell the two apart.
  const help = spawnSync(process.execPath, [cli, "--help"], { encoding: "utf8" }).stdout ?? "";
  if (!help.includes("[--check]")) {
    quit(2, `design tokens: the kit at ${cli} is too old: it cannot build only a site's changes.`, "Update that checkout, then run this again.");
  }
  return resolve(cli);
}

const cli = kit();
const run = (...args) => spawnSync(process.execPath, [cli, ...args], { cwd: ROOT, stdio: "inherit" }).status === 0;

if (!existsSync(CONFIG)) quit(1, `design tokens: no ${rel(CONFIG)} in the repository root.`);
const config = JSON.parse(readFileSync(CONFIG, "utf8"));
if (!config.outputs?.css) quit(1, "design tokens: zer0.design.json has no `outputs.css`.");
const dest = resolve(ROOT, config.outputs.css);

if (!process.argv.includes("--check")) process.exit(run("build") ? 0 : 1);

const problems = [];
const problem = (message) => problems.push(message);

// The kit's two checks.
if (!run("build", "--check")) problem("the stylesheet is not what zer0.design.json builds. Run: node scripts/generate_design_tokens.mjs");
const scan = dirname(rel(dest));
if (!run("check", scan, "--literals", scan)) problem(`zer0-design check ${scan} --literals ${scan} failed (output above)`);

// The site's four.
const walk = (path, out = []) => {
  if (!existsSync(path)) return out;
  if (statSync(path).isDirectory()) for (const name of readdirSync(path)) walk(join(path, name), out);
  else out.push(path);
  return out;
};
const read = (file) => (existsSync(join(ROOT, file)) ? readFileSync(join(ROOT, file), "utf8") : "");
const generated = existsSync(dest) ? readFileSync(dest, "utf8") : "";
const declared = new Map([...generated.matchAll(/^\s*(--[\w-]+)\s*:\s*([^;]+);/gm)].map((m) => [m[1], m[2].trim()]));
const own = `--${config.prefix ?? "zer0"}-${OWN_GROUP}-`;

// 1. The file holds BASH's own tokens and nothing of the theme's. A theme token
//    in it is either an override, which repaints the site and is a brand
//    decision to record here first, or the whole set, built without
//    `emit: "changes"`.
const foreign = [...declared.keys()].filter((name) => !name.startsWith(own));
if (foreign.length) {
  problem(`${rel(dest)} declares ${foreign.length} theme token${foreign.length === 1 ? "" : "s"} (${foreign.slice(0, 3).join(", ")}${foreign.length > 3 ? ", …" : ""}); the site adds tokens and overrides none`);
}
//    And it holds values, not references (`"literal": true`). The browser
//    resolves a var() on <html>, so a dark band would inherit the light value.
const referenced = [...declared].filter(([, value]) => value.includes("var(")).map(([name]) => name);
if (referenced.length) problem(`${rel(dest)} declares ${referenced.join(", ")} as a var() reference; zer0.design.json needs "literal": true`);

// 2. The design layer loads the generated file before any rule of its own.
//    A rule placed above an @import switches the import off without an error.
const first = read(LOADER).replace(/\/\*[\s\S]*?\*\//g, "").trimStart().split(";")[0];
if (!first.startsWith("@import") || !first.includes(basename(dest))) {
  problem(`${LOADER} must start with an @import of ${basename(dest)}; without it no page loads the tokens`);
}

// 3. Every one of the site's tokens a stylesheet or template reads is one the
//    file declares. A misspelled name would render as no colour at all.
const reads = new RegExp(`${own}[\\w-]+`, "g");
for (const dir of READERS) {
  for (const file of walk(join(ROOT, dir))) {
    if (file === dest || !/\.(css|scss|html)$/.test(file)) continue;
    for (const hit of new Set(readFileSync(file, "utf8").match(reads) ?? [])) {
      if (!declared.has(hit)) problem(`${rel(file)} reads ${hit}, which ${rel(dest)} does not declare`);
    }
  }
}

// 4. The logo palette agrees with the brand's other records of it.
const block = /^theme_color:\n((?:[ \t]+.*\n?)*)/m.exec(read(LOGO_RECORDS.config))?.[1] ?? "";
const mirror = read(LOGO_RECORDS.mirror);
for (const [name, value] of declared) {
  if (!name.startsWith(`${own}logo-`)) continue;
  const colour = name.slice(`${own}logo-`.length);
  const inConfig = new RegExp(`^[ \\t]+${colour}:\\s*["'](#[0-9a-fA-F]{3,8})["']`, "m").exec(block)?.[1];
  const inMirror = new RegExp(`^\\s*${colour}\\s*-\\s*(#[0-9a-fA-F]{3,8})`, "im").exec(mirror)?.[1];
  if (inConfig?.toLowerCase() !== value.toLowerCase()) {
    problem(`${OWN_GROUP}.logo.${colour} is ${value} but ${LOGO_RECORDS.config} theme_color.${colour} is ${inConfig ?? "absent"}`);
  }
  if (inMirror?.toLowerCase() !== value.toLowerCase()) {
    problem(`${OWN_GROUP}.logo.${colour} is ${value} but ${LOGO_RECORDS.mirror} says ${inMirror ?? "nothing"} for ${colour}`);
  }
}

for (const message of problems) console.error(`✗ ${message}`);
console.log(
  problems.length
    ? `design tokens: FAIL (${problems.length} problem${problems.length === 1 ? "" : "s"})`
    : `design tokens: PASS (${rel(dest)}, ${declared.size} custom properties)`,
);
process.exit(problems.length ? 1 : 0);
