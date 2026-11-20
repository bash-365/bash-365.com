#!/usr/bin/env node
// =============================================================================
// scripts/compare_design_tokens.mjs — prove a design-layer change repainted nothing
// =============================================================================
// Opens the same pages of two builds of the site in a real browser, in light
// and in dark mode, and compares what the browser computed:
//
//   - for every element (and its ::before / ::after): colours, background
//     image, border colours and radii, shadows, outline and decoration colours;
//   - for <html> and every block that scopes its own colour mode
//     (data-bs-theme, data-theme): every custom property a stylesheet declares.
//
// Use it when a change moves values into tokens (design/bash.tokens.json) or
// swaps one token for another and the claim is "no visual change". Build the
// site before and after, serve both (python3 -m http.server is enough), then:
//
//   node scripts/compare_design_tokens.mjs --before http://127.0.0.1:4601 \
//                                          --after  http://127.0.0.1:4602 \
//        [--paths /,/services/erp/] [--added --zer0-bash-] [--out report.json]
//
// A custom property that exists in only one build is a difference unless its
// name starts with an --added prefix; those are listed as added. Exit 1 on any
// difference, 2 on a usage error.
//
// Pages load with JavaScript off, so both builds present the same static
// markup: with it on, lazy-image, scroll-spy and wikilink scripts change the
// DOM on their own clock and the two snapshots stop lining up. The stylesheets
// are what is under test, and they apply the same way either way. Hover and
// focus states are not driven; the custom properties they read are compared.
//
// Dev dependency: @playwright/test, the same one verify/runner.mjs uses.
// =============================================================================
import fs from "node:fs";
import path from "node:path";
import { chromium } from "@playwright/test";

const argv = process.argv.slice(2);
const flag = (name, fallback) => {
  const i = argv.indexOf(name);
  return i < 0 || argv[i + 1] === undefined ? fallback : argv[i + 1];
};
const BEFORE = flag("--before", "").replace(/\/$/, "");
const AFTER = flag("--after", "").replace(/\/$/, "");
if (!BEFORE || !AFTER) {
  console.error("usage: compare_design_tokens.mjs --before <url> --after <url> [--paths a,b] [--added prefix,prefix] [--out file]");
  process.exit(2);
}
// The pages the BASH design layer styles, one page of the theme's own layout
// for each kind (toolkit doc, news home), and the page that shows the dark
// constellation stage.
const PATHS = flag(
  "--paths",
  "/,/services/,/services/erp/,/case-studies/qad-mfgpro-upgrade/,/about/,/contact/,/ai-operations/,/privacy/,/tools/partners/constellation-engine/,/news/",
).split(",").map((p) => p.trim()).filter(Boolean);
const ADDED = flag("--added", "--zer0-bash-").split(",").map((p) => p.trim()).filter(Boolean);
const OUT = flag("--out", "");
const MODES = ["light", "dark"];
// What a colour, radius or shadow token can change on screen.
const PROPS = [
  "color", "background-color", "background-image",
  "border-top-color", "border-right-color", "border-bottom-color", "border-left-color",
  "border-top-left-radius", "border-top-right-radius", "border-bottom-right-radius", "border-bottom-left-radius",
  "box-shadow", "text-shadow", "outline-color", "text-decoration-color", "caret-color", "fill", "stroke",
];

// Runs in the page. Returns one row per element and the custom properties of every colour-mode scope.
function snapshot(props) {
  // One space between tokens, and no origin in url(): the two builds are served from different ports.
  const norm = (s) => s.replace(/\s+/g, " ").trim().split(location.origin).join("");
  const label = (el) => {
    const cls = typeof el.className === "string" && el.className.trim() ? `.${el.className.trim().split(/\s+/).join(".")}` : "";
    return `${el.tagName.toLowerCase()}${el.id ? `#${el.id}` : ""}${cls}`;
  };
  const read = (style) => props.map((p) => norm(style.getPropertyValue(p)));
  const elements = [...document.querySelectorAll("*")].map((el) => {
    const row = { label: label(el), self: read(getComputedStyle(el)) };
    for (const pseudo of ["::before", "::after"]) {
      const style = getComputedStyle(el, pseudo);
      const content = style.getPropertyValue("content");
      if (content && content !== "none" && content !== "normal") row[pseudo] = read(style);
    }
    return row;
  });
  // Custom property names: whatever a same-origin stylesheet declares, plus
  // whatever the browser lists on the computed style.
  const names = new Set();
  const collect = (rules) => {
    for (const rule of rules) {
      if (rule.style) for (const name of rule.style) if (name.startsWith("--")) names.add(name);
      if (rule.styleSheet) { try { collect(rule.styleSheet.cssRules); } catch { /* cross-origin */ } }
      if (rule.cssRules) collect(rule.cssRules);
    }
  };
  for (const sheet of document.styleSheets) { try { collect(sheet.cssRules); } catch { /* cross-origin */ } }
  const scopes = [...document.querySelectorAll("html, [data-bs-theme], [data-theme]")].map((el) => {
    const style = getComputedStyle(el);
    for (const name of style) if (name.startsWith("--")) names.add(name);
    const custom = {};
    for (const name of [...names].sort()) {
      const value = norm(style.getPropertyValue(name));
      if (value) custom[name] = value;
    }
    return { label: label(el), custom };
  });
  return { mode: document.documentElement.getAttribute("data-bs-theme"), elements, scopes };
}

async function capture(browser, base, route, mode) {
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 }, colorScheme: mode, reducedMotion: "reduce", javaScriptEnabled: false,
  });
  const page = await context.newPage();
  const response = await page.goto(base + route, { waitUntil: "load" });
  if (!response || response.status() !== 200) throw new Error(`${base}${route} answered ${response ? response.status() : "nothing"}`);
  await page.waitForLoadState("networkidle").catch(() => {});
  // The theme's own script would set the mode; with scripts off, set it the way that script does.
  await page.evaluate((m) => document.documentElement.setAttribute("data-bs-theme", m), mode);
  await page.waitForTimeout(250);
  const result = await page.evaluate(snapshot, PROPS);
  await context.close();
  return result;
}

function compare(before, after) {
  const differences = [];
  const added = [];
  if (before.elements.length !== after.elements.length) {
    differences.push({ kind: "structure", before: `${before.elements.length} elements`, after: `${after.elements.length} elements` });
  }
  let values = 0;
  const count = Math.min(before.elements.length, after.elements.length);
  for (let i = 0; i < count; i++) {
    const b = before.elements[i];
    const a = after.elements[i];
    if (b.label !== a.label) {
      differences.push({ kind: "structure", index: i, before: b.label, after: a.label });
      continue;
    }
    for (const part of ["self", "::before", "::after"]) {
      if (!b[part] && !a[part]) continue;
      if (!b[part] || !a[part]) {
        differences.push({ kind: "pseudo", element: b.label, part, before: Boolean(b[part]), after: Boolean(a[part]) });
        continue;
      }
      PROPS.forEach((prop, k) => {
        values++;
        if (b[part][k] !== a[part][k]) {
          differences.push({ kind: "paint", element: b.label, index: i, part, property: prop, before: b[part][k], after: a[part][k] });
        }
      });
    }
  }
  const scopes = Math.min(before.scopes.length, after.scopes.length);
  if (before.scopes.length !== after.scopes.length) {
    differences.push({ kind: "structure", before: `${before.scopes.length} colour-mode scopes`, after: `${after.scopes.length} colour-mode scopes` });
  }
  let custom = 0;
  for (let i = 0; i < scopes; i++) {
    const b = before.scopes[i];
    const a = after.scopes[i];
    for (const name of new Set([...Object.keys(b.custom), ...Object.keys(a.custom)])) {
      custom++;
      if (b.custom[name] === a.custom[name]) continue;
      const isNew = b.custom[name] === undefined && ADDED.some((prefix) => name.startsWith(prefix));
      (isNew ? added : differences).push({
        kind: "custom-property", scope: a.label, property: name, before: b.custom[name] ?? null, after: a.custom[name] ?? null,
      });
    }
  }
  return { elements: count, values, scopes, custom, differences, added };
}

const browser = await chromium.launch();
const report = { before: BEFORE, after: AFTER, modes: MODES, properties: PROPS, added_prefixes: ADDED, pages: [] };
let total = 0;
try {
  for (const route of PATHS) {
    for (const mode of MODES) {
      const [before, after] = [await capture(browser, BEFORE, route, mode), await capture(browser, AFTER, route, mode)];
      const result = compare(before, after);
      if (before.mode !== mode || after.mode !== mode) {
        result.differences.push({ kind: "mode", expected: mode, before: before.mode, after: after.mode });
      }
      total += result.differences.length;
      // The site's own variables and the link variables, as each scope computed them: the evidence a reader checks by eye.
      const shown = (scope) => Object.fromEntries(Object.entries(scope.custom).filter(([name]) => /^--(bash-|zer0-bash-|bs-link-)/.test(name)));
      report.pages.push({
        path: route, mode, ...result,
        added: [...new Set(result.added.map((d) => d.property))].sort(),
        scopes_after: after.scopes.map((scope) => ({ scope: scope.label, custom: shown(scope) })),
      });
      console.log(
        `${result.differences.length ? "✗" : "✓"} ${route} [${mode}]  ${result.elements} elements, ${result.values} paint values, ` +
          `${result.custom} custom properties on ${result.scopes} scopes: ${result.differences.length} differences`,
      );
      for (const d of result.differences.slice(0, 20)) console.log(`    ${JSON.stringify(d)}`);
      if (result.differences.length > 20) console.log(`    … ${result.differences.length - 20} more`);
    }
  }
} finally {
  await browser.close();
}
report.differences = total;
if (OUT) {
  fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
  fs.writeFileSync(OUT, `${JSON.stringify(report, null, 2)}\n`);
  console.log(`wrote ${OUT}`);
}
console.log(total ? `design compare: FAIL (${total} differences)` : `design compare: PASS (0 differences over ${report.pages.length} page and mode pairs)`);
process.exit(total ? 1 : 0);
