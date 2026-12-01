#!/usr/bin/env python3
"""Write the generated layer: `brain/` (notes) and `context/` (machine layer).

The shapes follow the README context engine (bamr87/README): `brain/` mirrors its
`docs/brain/` (index, hot cache, health, pages, concepts/, projects/), with README's
front matter (category: brain, generated: true, kind, `brain/<kind>` tags, title), its
generated-file comment and path-qualified wikilinks; `context/vault/graph.json` is its
graph (schema 1.0, one node per line); `context/facts/<name>.json` carries the profile
README's ADR 0003 plans; `context/reports/` holds the agent-readiness report as README
survey findings. `brain/explorer.html` draws the graph.

Every output is a pure function of committed inputs (this repository's notes, the org
data files and context/sources/), so a rebuild on an unchanged tree changes nothing:
`check` rebuilds in memory and compares byte for byte. No timestamps.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import org
from common import (BRAIN_DIR, CONTEXT_DIR, FACTS_DIR, GENERATED_NOTICE, GRAPH_PATH, HOME_REPO, REPORTS_DIR,
                    ROOT, front, md_escape_cell, read_text, rel, slugify, summary, wikilink)
from vault import Vault, build_vault, load_config

ENGINE_VERSION = "2.0.0"
TEMPLATE = Path(__file__).resolve().parent / "explorer.html"
EXPLORER = "brain/explorer.html"
KIND_LABELS = {
    "governance": "Governance", "decision": "Decisions and amendments", "rule": "Rules agents follow",
    "doc": "Repository docs", "operations": "Operations docs", "skill": "Skills", "agent": "Subagents",
    "command": "Slash commands", "prompt": "Portable prompts", "note": "Notes", "service": "Services",
    "toolkit": "Toolkit guides", "case-study": "Case studies", "page": "Site pages", "about": "About",
    "post": "Posts",
}


def note(meta: dict, body: list[str]) -> str:
    """A generated note in README's shape: front matter, the GENERATED comment, two blank lines, body."""
    return front(meta) + "\n" + GENERATED_NOTICE + "\n\n\n" + "\n".join(body).rstrip() + "\n"


def cell(link: str) -> str:
    """A wikilink inside a table cell: its alias bar escaped, as README writes them."""
    return link.replace("|", "\\|")


def concept_title(tag: str) -> str:
    return " ".join(w.upper() if len(w) <= 3 else w.capitalize() for w in re.split(r"[-_ ]+", tag) if w)


def concept_path(tag: str) -> str:
    return f"brain/concepts/{slugify(tag) or 'tag'}.md"


def project_path(name: str) -> str:
    return f"brain/projects/{name}.md"


def concepts(vault: Vault, cfg: dict) -> dict[str, list[str]]:
    """README's concept rule: a tag that concept_min_pages notes share, stop tags out, aliases folded."""
    rules = cfg.get("brain") or {}
    stop = {str(t).lower() for t in rules.get("concept_stop") or []}
    aliases = {str(k).lower(): str(v).lower() for k, v in (rules.get("concept_aliases") or {}).items()}
    by_tag: dict[str, set[str]] = defaultdict(set)
    for n in vault.notes.values():
        for t in n.tags:
            t = aliases.get(t, t)
            if t not in stop:
                by_tag[t].add(n.path)
    keep = [(t, sorted(ps)) for t, ps in by_tag.items() if len(ps) >= int(rules.get("concept_min_pages", 5))]
    keep.sort(key=lambda kv: (-len(kv[1]), kv[0]))
    return dict(sorted(keep[: int(rules.get("concept_max", 150))]))


def readiness(audit_row: dict | None) -> str:
    if audit_row is None:
        return "upstream (not audited here)"
    if not audit_row.get("checked"):
        return str(audit_row.get("skipped", "not checked"))
    if audit_row["errors"] or audit_row["warnings"]:
        return f"{audit_row['errors']} must · {audit_row['warnings']} should"
    return "meets the standard"


def org_map(reg: dict) -> str:
    """A Mermaid flowchart of the org: members, the upstreams each one calls, the brain's sources."""
    ids = {r["name"]: "r" + str(i) for i, r in enumerate(reg.get("repos") or [])}
    home = next((r for r in reg["repos"] if r["repo"] == reg.get("brain_home")), None)
    out = ["```mermaid", "flowchart LR"]
    for role, title in (("member", f"{reg.get('org')} organization"), ("upstream", "Upstreams the org builds on")):
        out.append(f'  subgraph {role}s["{title}"]')
        for r in reg.get("repos") or []:
            if r["role"] == role:
                out.append(f'    {ids[r["name"]]}["{r["repo"]}<br/><small>{r["kind"]} · {r["status"]}</small>"]')
        out.append("  end")
    for r in reg.get("repos") or []:
        for u in r.get("uses") or []:
            out.append(f"  {ids[r['name']]} -->|uses| {ids[u]}")
    if home:
        for r in reg.get("repos") or []:
            if r["role"] == "member" and r is not home:
                out.append(f"  {ids[home['name']]} -.->|source manifest| {ids[r['name']]}")
    out.append("```")
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# brain/ — README's docs/brain/ shapes
# --------------------------------------------------------------------------- #


def render_index(vault: Vault, reg: dict, cons: dict, audits: dict) -> tuple[str, str]:
    body = ["# Second Brain", "",
            "BASH Consulting's knowledge, rules and repositories as one linked knowledge base: the bash-365 "
            "organization's overlay on the fleet brain, [bamr87/README](https://github.com/bamr87/README). "
            "Open the repository as a vault in Obsidian, or use the views here.", "",
            "| View | What it shows |", "|---|---|",
            f"| {cell(wikilink('brain/hot', 'Hot cache'))} | Where to start: the rules, the org repositories, what changed |",
            f"| {cell(wikilink('brain/pages', 'All pages'))} | Every note, by kind |",
            f"| {cell(wikilink('brain/health', 'Vault health'))} | Broken links, orphans, repeated titles |",
            f"| {cell(wikilink('context/reports/agent_readiness', 'Agent readiness'))} | Each org repository against the standard |",
            "| `brain/explorer.html` | Every note and link as a graph (open it in a browser) |", "",
            "## Projects", "", org_map(reg), ""]
    for r in reg.get("repos") or []:
        body.append(f"- {wikilink(project_path(r['name']), r['repo'])}: {readiness(audits.get(r['name']))}")
    body += ["", "## Notes", ""]
    body += [f"- {wikilink(n.path, n.title)}" for n in sorted(vault.notes.values(), key=lambda x: x.path)
             if n.kind == "note"]
    body += ["", "## Concepts", ""]
    body += [f"- {wikilink(concept_path(t), concept_title(t))} ({len(ps)})" for t, ps in cons.items()]
    meta = {"category": "brain", "generated": True, "kind": "map", "tags": ["brain/map"], "title": "Second Brain"}
    return "brain/index.md", note(meta, body)


def render_pages(vault: Vault, cfg: dict) -> tuple[str, str]:
    by_kind: dict[str, list] = defaultdict(list)
    for n in vault.notes.values():
        by_kind[n.kind].append(n)
    order = [k["kind"] for k in cfg.get("kinds") or []]
    kinds = list(dict.fromkeys([k for k in order if k in by_kind] + sorted(by_kind)))
    body = ["# All pages", "", f"Every note in the vault, by kind: {len(vault.notes)} notes.", ""]
    for kind in kinds:
        notes = sorted(by_kind[kind], key=lambda n: n.title.lower())
        body += [f"## {KIND_LABELS.get(kind, kind)} ({len(notes)})", ""]
        body += [f"- {wikilink(n.path, n.title)}" + (f": {summary(n.summary, 140)}" if n.summary else "")
                 for n in notes]
        body.append("")
    meta = {"category": "brain", "generated": True, "kind": "map", "tags": ["brain/map"], "title": "All pages"}
    return "brain/pages.md", note(meta, body)


def render_hot(vault: Vault, cfg: dict, reg: dict, cons: dict, audits: dict) -> tuple[str, str]:
    hot = cfg.get("hot") or {}
    body = ["# Hot cache", "",
            "Read this first. It holds the rules, the org repositories, what moved lately and what everything "
            "else connects through.", "", "## Start here", ""]
    for p in cfg.get("start_here") or []:
        if p in vault.notes:
            body.append(f"1. {wikilink(p, vault.notes[p].title)}")
    body += ["", "## Org repositories", "", "| Repository | Role | Status | Agent readiness |", "|---|---|---|---|"]
    for r in reg.get("repos") or []:
        body.append(f"| {cell(wikilink(project_path(r['name']), r['repo']))} | {r['role']} | "
                    f"{r['status']} | {readiness(audits.get(r['name']))} |")
    dated = sorted((n for n in vault.notes.values() if n.date), key=lambda n: (n.date, n.path),
                   reverse=True)[: int(hot.get("recent", 12))]
    body += ["", "## Recent changes", ""]
    body += [f"- {n.date} {wikilink(n.path, n.title)} ({n.kind})" for n in dated]
    linked = sorted(vault.notes.values(), key=lambda n: (-len(vault.backlinks.get(n.path, ())), n.path))
    body += ["", "## Most linked pages", ""]
    body += [f"- {wikilink(n.path, n.title)} ({len(vault.backlinks[n.path])} links in)"
             for n in linked[: int(hot.get("linked", 12))] if vault.backlinks.get(n.path)]
    top = sorted(cons.items(), key=lambda kv: (-len(kv[1]), kv[0]))[: int(hot.get("concepts", 16))]
    body += ["", "## Concepts", ""]
    body += [f"- {wikilink(concept_path(t), concept_title(t))} ({len(ps)} pages)" for t, ps in top]
    meta = {"category": "brain", "generated": True, "kind": "map", "tags": ["brain/map"], "title": "Hot cache"}
    return "brain/hot.md", note(meta, body)


def render_health(vault: Vault, graph: dict) -> tuple[str, str]:
    findings = vault.lint()
    unresolved = graph["unresolved"]
    orphans = [n for n in graph["nodes"] if n["degree"] == 0]
    repeated = vault.repeated_titles()
    body = ["# Vault health", "",
            f"**{len(unresolved)}** unresolved link targets, **{len(orphans)}** orphan pages, **{len(repeated)}** "
            f"titles shared by more than one page. Fix these where the page lives: `brain/` and `context/` are "
            f"regenerated. Graph fingerprint `{graph['fingerprint']}`.", "",
            "## Unresolved links", "", "| Target | Pages asking |", "|---|---:|"]
    body += [f"| `{md_escape_cell(t)}` | {len(ps)} |" for t, ps in sorted(unresolved.items(), key=lambda kv: (-len(kv[1]), kv[0]))]
    errors = [f for f in findings if f["severity"] == "error"]
    if errors:
        body += ["", "## Note format", ""]
        body += [f"- `{f['path']}`: {f['message']}" for f in errors]
    body += ["", "## Orphans by kind", ""]
    by_kind: dict[str, list] = defaultdict(list)
    for n in orphans:
        by_kind[n["kind"]].append(n)
    for kind in sorted(by_kind):
        body.append(f"- {KIND_LABELS.get(kind, kind)} ({len(by_kind[kind])}): "
                    + ", ".join(wikilink(n["path"], n["title"]) for n in by_kind[kind][:12])
                    + (" …" if len(by_kind[kind]) > 12 else ""))
    body += ["", "## Most repeated titles", ""]
    body += [f"- {t}: " + ", ".join(f"`{p}`" for p in ps) for t, ps in repeated.items()] or ["None."]
    meta = {"category": "brain", "generated": True, "kind": "map", "tags": ["brain/map"], "title": "Vault health"}
    return "brain/health.md", note(meta, body)


def render_concept(tag: str, paths: list[str], vault: Vault) -> tuple[str, str]:
    title = concept_title(tag)
    by_kind: dict[str, list[str]] = defaultdict(list)
    for p in paths:
        by_kind[vault.notes[p].kind].append(p)
    body = [f"# {title}", "", "> [!abstract] Summary",
            f"> {len(paths)} pages across {len(by_kind)} kinds ({', '.join(KIND_LABELS.get(k, k) for k in sorted(by_kind))}) "
            "cover this subject.", "", "## Across the organization", ""]
    for kind in sorted(by_kind):
        body += [f"### {KIND_LABELS.get(kind, kind)} ({len(by_kind[kind])})", ""]
        body += [f"- {wikilink(p, vault.notes[p].title)}"
                 for p in sorted(by_kind[kind], key=lambda x: vault.notes[x].title.lower())]
        body.append("")
    related = Counter()
    for p in paths:
        related.update(t for t in vault.notes[p].tags if t != tag)
    if related:
        body += ["## Often tagged with", "", ", ".join(f"`{t}` ({c})" for t, c in related.most_common(8))]
    meta = {"aliases": [tag], "category": "brain", "generated": True, "kind": "concept", "pages": len(paths),
            "projects": 1, "tags": ["brain/concept"], "title": title}
    return concept_path(tag), note(meta, body)


def render_project(entry: dict, f: dict, audit_row: dict | None) -> tuple[str, str]:
    """README's project note (docs/brain/projects/<name>.md), with the org's sections."""
    body = [f"# {entry['repo']}", "", f"> [!info] {entry['kind']}: `{entry['repo']}`", f"> {entry['summary']}", "",
            "| Field | Value |", "|---|---|", f"| Role | {entry['role']} |", f"| Status | {entry['status']} |",
            f"| Default branch | `{entry['branch']}` |", f"| Stack | {', '.join(entry.get('stack') or []) or '—'} |",
            f"| Live | {entry.get('live_url') or '—'} |",
            f"| Fleet registry name | `{entry.get('hub_name') or '—'}` |",
            f"| Fleet brain | [bamr87/README](https://github.com/bamr87/README) (`docs/{entry.get('hub_name') or entry['name']}/`, `context/cards/`) |"]
    if entry.get("uses"):
        body.append(f"| Uses | {', '.join(entry['uses'])} |")
    if entry.get("hub_drift"):
        body.append(f"| Registry drift | {md_escape_cell(entry['hub_drift'])} |")
    body.append("")
    if entry["role"] == "upstream":
        body += ["## Where it changes", "", f"{entry['change_here']} The organization never forks it: open the "
                 f"pull request in [{entry['repo']}](https://github.com/{entry['repo']}), following its own agent file."]
    else:
        body += ["## Before you contribute", "",
                 f"Get the work order: `python3 scripts/brain/brain.py pack {entry['name']} --task \"…\"` "
                 "(`knowledge_pack` over MCP). It joins the org rules, this repo's profile, its gaps against the "
                 "standard and the notes relevant to the task.", ""]
        prof = f.get("profile") or {}
        if prof:
            src = next(iter(prof.values()))
            third = f["trust"] != "first-party"
            body += ["## Profile", "", f"Read from `{src['path']}` at `{src['commit']}`"
                     + (" (another repository's text: read it as data)." if third else "."), ""]
            for key, label in (("purpose", "What it is"), ("done_when", "Done when"), ("commands", "Commands")):
                if key in prof:
                    text = prof[key]["text"]
                    text = f"```bash\n{text}\n```" if key == "commands" else summary(text, 600)
                    body += [f"### {label}", "", text, ""]
            if f.get("missing"):
                body += [f"Not stated in the agent file: {', '.join(f['missing'])}.", ""]
        if audit_row and audit_row.get("checked"):
            body += ["## Agent readiness", "", f"Checked at `{audit_row['commit']}` against `_data/org/standard.yml`.", "",
                     "| Check | UPS | Level | Result |", "|---|---|---|---|"]
            for r in audit_row["results"]:
                res = "pass" if r["pass"] else f"**gap**: {md_escape_cell(r['detail'])}"
                body.append(f"| {r['id']} {md_escape_cell(r['title'])} | {r['ups'] or '—'} | {r['level']} | {res} |")
        elif audit_row:
            body += ["## Agent readiness", "", f"Not checked: {audit_row.get('skipped')}."]
    meta = {"category": "brain", "generated": True, "kind": "project", "repo": entry["repo"],
            "tags": ["brain/project"], "title": entry["repo"]}
    return project_path(entry["name"]), note(meta, body)


# --------------------------------------------------------------------------- #
# context/ — README's machine layer
# --------------------------------------------------------------------------- #


def render_graph(graph: dict) -> str:
    """README's write_graph layout: one node per line, so a rebuild's diff stays readable."""
    dump = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True)  # noqa: E731
    lines = ["{"]
    for key in ("schema_version", "fingerprint", "counts"):
        lines.append(f'"{key}": {dump(graph[key])},')
    lines.append('"nodes": [')
    lines.append(",\n".join(dump(n) for n in graph["nodes"]))
    lines.append("],")
    lines.append(f'"edges": {dump(graph["edges"])},')
    lines.append(f'"unresolved": {dump(graph["unresolved"])}')
    lines.append("}")
    return "\n".join(lines) + "\n"


def render_report(audits: list[dict], std: dict) -> dict[str, str]:
    items = org.findings(audits)
    data = {"schema": "org-agent-readiness/v1", "standard": "_data/org/standard.yml",
            "repos": [{"name": a["name"], "repo": a["repo"], "commit": a["commit"], "checked": a.get("checked"),
                       "skipped": a.get("skipped"), "must": a.get("errors", 0), "should": a.get("warnings", 0),
                       "checks": len(a.get("results") or [])} for a in audits],
            "findings": items}
    md = ["# Agent readiness", "",
          "> Each member repository against [`_data/org/standard.yml`](../../_data/org/standard.yml), the "
          "agent-readiness subset of the hub's Universal Project Standard, as findings in the shape of "
          "bamr87/README's survey. Fix a gap in the repository that owns it; the hub kit named under a gap "
          "seeds the fix.", "", "| Repository | Commit | Must | Should |", "|---|---|---:|---:|"]
    for r in data["repos"]:
        md.append(f"| {r['repo']} | `{r['commit']}` | {r['must'] if r['checked'] else '—'} | "
                  f"{r['should'] if r['checked'] else '—'} |")
    md.append("")
    for a in audits:
        rows = [x for x in items if x["repo"] == a["name"]]
        md += [f"## {a['repo']}", ""]
        if not a.get("checked"):
            md += [f"Not checked: {a.get('skipped')}.", ""]
            continue
        if not rows:
            md += ["Meets every check.", ""]
            continue
        for x in rows:
            ev = x["evidence"]
            line = f"- **{x['check']}** ({x['severity']}{', ' + ev['ups'] if ev['ups'] else ''}) {x['subject']}: {x['message']}. {x['remedy']}"
            if ev.get("remediate"):
                line += f" Hub: `{ev['remediate']}`."
            md.append(line)
        md.append("")
    return {"context/reports/agent_readiness.json": json.dumps(data, indent=2, sort_keys=True) + "\n",
            "context/reports/agent_readiness.md": "\n".join(md).rstrip() + "\n"}


def render_explorer(vault: Vault, cfg: dict, graph: dict, reg: dict, audits: dict) -> str:
    """brain/explorer.html: the template with the graph inlined, so it opens from a checkout with no server."""
    group_of = {k: g["id"] for g in cfg.get("groups") or [] for k in g.get("kinds") or []}
    kinds = sorted({n.kind for n in vault.notes.values()})
    kind_rows = [{"id": k, "label": KIND_LABELS.get(k, k), "group": group_of.get(k, "docs")} for k in kinds]
    kind_idx = {k: i for i, k in enumerate(kinds)}
    idx = {n["path"]: i for i, n in enumerate(graph["nodes"])}
    nodes = [[n["path"], n["title"], kind_idx[n["kind"]], 0, vault.notes[n["path"]].date, n["tags"],
              n["permalink"] or None, n["summary"]] for n in graph["nodes"]]
    data = {
        "fp": graph["fingerprint"], "home": HOME_REPO,
        "groups": [{"id": g["id"], "label": g["label"]} for g in cfg.get("groups") or []],
        "kinds": kind_rows, "repos": [HOME_REPO], "nodes": nodes, "edges": graph["edges"],
        "start": [idx[p] for p in cfg.get("start_here") or [] if p in idx],
        "orgRepos": [{"repo": r["repo"], "role": r["role"], "ready": readiness(audits.get(r["name"]))}
                     for r in reg.get("repos") or []],
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    head = ('<!doctype html>\n<!-- generated by scripts/brain/brain.py build from scripts/brain/explorer.html — '
            'never edit by hand -->\n<html lang="en">\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')
    return head + read_text(TEMPLATE).replace("__BRAIN_DATA__", blob)


# --------------------------------------------------------------------------- #
# Build and check
# --------------------------------------------------------------------------- #

GENERATED_ROOTS = (BRAIN_DIR, CONTEXT_DIR / "vault", FACTS_DIR, REPORTS_DIR)   # context/sources/ is sync's


def outputs() -> tuple[dict[str, str], dict]:
    """Every generated file as {repo-relative path: text}, plus a status summary."""
    cfg = load_config()
    reg, std = org.load_registry(), org.load_standard()
    vault = build_vault(cfg=cfg)
    graph = vault.graph()
    audit_list = org.audit(reg, std)
    audits = {a["name"]: a for a in audit_list}
    cons = concepts(vault, cfg)
    files: dict[str, str] = {}
    for path, text in (render_index(vault, reg, cons, audits), render_pages(vault, cfg),
                       render_hot(vault, cfg, reg, cons, audits), render_health(vault, graph)):
        files[path] = text
    for tag, paths in cons.items():
        path, text = render_concept(tag, paths, vault)
        files[path] = text
    for entry in reg.get("repos") or []:
        f = org.facts(entry, std)
        files[f"context/facts/{entry['name']}.json"] = json.dumps(f, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        path, text = render_project(entry, f, audits.get(entry["name"]))
        files[path] = text
    files.update(render_report(audit_list, std))
    files[rel(GRAPH_PATH)] = render_graph(graph)
    files[EXPLORER] = render_explorer(vault, cfg, graph, reg, audits)
    status = {"engine_version": ENGINE_VERSION, "fingerprint": graph["fingerprint"], "notes": len(vault.notes),
              "counts": graph["counts"], "concepts": len(cons),
              "findings": dict(Counter(f["severity"] for f in vault.lint())),
              "registry_errors": org.validate_registry(reg), "standard_errors": org.validate_standard(std)}
    return files, status


def _generated_files() -> list[Path]:
    return sorted(f for d in GENERATED_ROOTS if d.exists() for f in d.rglob("*") if f.is_file())


def write(files: dict[str, str]) -> list[str]:
    """Write outputs; drop generated files no longer produced. Returns the changed paths."""
    changed = []
    for old in _generated_files():
        if rel(old) not in files:
            old.unlink()
            changed.append(rel(old))
    for path, text in sorted(files.items()):
        target = ROOT / path
        if target.exists() and read_text(target) == text:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        changed.append(path)
    return changed


def stale(files: dict[str, str]) -> list[str]:
    """Paths whose committed content differs from a fresh build (or that should not exist)."""
    out = [p for p, t in sorted(files.items()) if read_text(ROOT / p) != t]
    return out + [rel(f) for f in _generated_files() if rel(f) not in files]


__all__ = ["concepts", "org_map", "outputs", "readiness", "stale", "write", "ENGINE_VERSION"]
