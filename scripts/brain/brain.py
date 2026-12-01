#!/usr/bin/env python3
"""The org brain: BASH Consulting's knowledge, rules and repositories, the bash-365
organization's overlay on the fleet brain (bamr87/README).

It follows the README context engine (`python3 -m scripts.context_engine …` there):
the same verbs, the same layout (`notes/` hand-written, `brain/` generated notes,
`context/` machine layer), the same note and graph formats. The vault is this
repository read in place, under README's collect rules (`_data/org/brain.yml`). On
top of it sit the organization's own: the registry of org repos, the agent-readiness
standard, and the work order (`pack`, ADR 0003's `knowledge_pack`) an agent reads
before contributing to any org repository. Standard library only. Guide: docs/brain.md.

    python3 scripts/brain/brain.py hot                         # where to start
    python3 scripts/brain/brain.py query erp migration         # ranked notes
    python3 scripts/brain/brain.py note "The deterministic-first doctrine"
    python3 scripts/brain/brain.py neighbours AGENTS.md --depth 2
    python3 scripts/brain/brain.py projects                    # the org registry
    python3 scripts/brain/brain.py facts bash-365-apex         # a repo's profile and facts
    python3 scripts/brain/brain.py pack bash-365-apex --task "add a security.txt"
    python3 scripts/brain/brain.py audit                       # members vs _data/org/standard.yml
    python3 scripts/brain/brain.py status                      # freshness and counts
    python3 scripts/brain/brain.py sync [--workspace DIR]      # refresh context/sources/
    python3 scripts/brain/brain.py build                       # rewrite brain/ and context/
    python3 scripts/brain/brain.py check [--strict]            # the CI gate
    python3 scripts/brain/brain.py lint                        # vault health, read-only
    python3 scripts/brain/brain.py save "Title" "Body" --tag decisions --source AGENTS.md
    python3 scripts/brain/brain.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import generate  # noqa: E402
import org  # noqa: E402
from common import NOTES_DIR, ROOT, read_text, rel, scrub, slugify, summary  # noqa: E402
from vault import build_vault, load_config  # noqa: E402


def _print(obj, as_json: bool) -> None:
    if as_json:
        print(json.dumps(obj, indent=2, ensure_ascii=False))
    elif isinstance(obj, str):
        print(obj, end="" if obj.endswith("\n") else "\n")
    else:
        print(obj)


def cmd_hot(a) -> int:
    path = ROOT / "brain/hot.md"
    if a.live or not path.exists():
        _print(generate.outputs()[0]["brain/hot.md"], False)
    else:
        _print(read_text(path), False)
    return 0


def cmd_query(a) -> int:
    rows = build_vault().search(" ".join(a.terms), limit=a.limit)
    if a.json:
        _print(rows, True)
        return 0
    if not rows:
        print("No note matches. The brain does not say; check the repository, or the fleet brain (bamr87/README).")
        return 1
    for r in rows:
        print(f"{r['score']:>6}  {r['path']}  ({r['kind']})\n        {r['title']}: {summary(r['summary'], 110)}")
    return 0


def cmd_note(a) -> int:
    v = build_vault()
    path = v.lookup(a.target)
    if not path:
        print(f"No note called {a.target!r}. Try: brain.py query {a.target}", file=sys.stderr)
        return 1
    n = v.notes[path]
    data = {"path": path, "title": n.title, "project": n.project, "kind": n.kind, "date": n.date,
            "tags": n.tags, "permalink": n.permalink, "summary": n.summary, "source_url": n.source_url,
            "links": v.outlinks(path)[: a.limit], "backlinks": sorted(v.backlinks.get(path, ()))[: a.limit]}
    if a.json:
        _print(data, True)
        return 0
    print(f"# {n.title}\n{path} · {n.kind}" + (f" · {n.date}" if n.date else ""))
    if n.permalink:
        print(f"site: https://www.bash-365.com{n.permalink}")
    print(f"\n{n.summary}\n")
    print("links →\n" + ("\n".join(f"  {p}" for p in data["links"]) or "  (none)"))
    print("← backlinks\n" + ("\n".join(f"  {p}" for p in data["backlinks"]) or "  (none)"))
    if a.body:
        print("\n" + n.body.strip())
    return 0


def cmd_neighbours(a) -> int:
    v = build_vault()
    path = v.lookup(a.target)
    if not path:
        print(f"No note called {a.target!r}.", file=sys.stderr)
        return 1
    rows = [{"path": p, "distance": d, "title": v.notes[p].title, "kind": v.notes[p].kind}
            for p, d in list(v.neighbours(path, a.depth).items())[: a.limit]]
    if a.json:
        _print(rows, True)
    else:
        for r in rows:
            print(f"{r['distance']}  {r['path']}  ({r['kind']})  {r['title']}")
    return 0


def cmd_projects(a) -> int:
    reg = org.load_registry()
    if a.check:
        errs = org.validate_registry(reg) + org.validate_standard(org.load_standard())
        for e in errs:
            print(f"error: {e}")
        print("registry OK" if not errs else f"{len(errs)} error(s)")
        return 1 if errs else 0
    rows = reg.get("repos") or []
    if a.json:
        _print(rows, True)
        return 0
    for r in rows:
        print(f"{r['repo']:<28} {r['role']:<9} {r['status']:<12} {summary(r['summary'], 80)}")
    return 0


def cmd_facts(a) -> int:
    reg, std = org.load_registry(), org.load_standard()
    entry = org.repo_entry(reg, a.name)
    if entry is None:
        print(f"{a.name!r} is not in _data/org/repos.yml", file=sys.stderr)
        return 1
    _print(org.facts(entry, std), True)
    return 0


def cmd_audit(a) -> int:
    rows = org.audit(org.load_registry(), org.load_standard())
    if a.repo:
        rows = [r for r in rows if a.repo.lower() in (r["name"].lower(), r["repo"].lower())]
    if a.json:
        _print(org.findings(rows), True)
        return 0
    must = 0
    for r in rows:
        if not r.get("checked"):
            print(f"{r['repo']}: not checked ({r.get('skipped')})")
            continue
        must += r["errors"]
        print(f"{r['repo']} @ {r['commit']}: {r['errors']} must · {r['warnings']} should")
        for c in r["results"]:
            if not c["pass"]:
                print(f"  {c['level']:<6} {c['id']} {c['title']}: {c['detail']}")
    return 1 if (a.strict and must) else 0


def cmd_pack(a) -> int:
    reg, std = org.load_registry(), org.load_standard()
    entry = org.repo_entry(reg, a.repo)
    if entry is None:
        print(f"{a.repo!r} is not in _data/org/repos.yml. Known: "
              + ", ".join(r["name"] for r in reg.get("repos") or []), file=sys.stderr)
        return 1
    p = org.pack(reg, std, entry, task=a.task or "", vault=build_vault())
    _print(p if a.json else org.render_pack(p, a.budget_tokens), a.json)
    return 0


def cmd_status(a) -> int:
    files, status = generate.outputs()
    status["committed_layer"] = "fresh" if not generate.stale(files) else "stale: run brain.py build"
    reg = org.load_registry()
    status["sources"] = {}
    for entry in reg.get("repos") or []:
        if entry.get("role") == "member" and entry["repo"] != reg.get("brain_home"):
            v = org.view_for(entry)
            status["sources"][entry["name"]] = v.commit if v.available else "not synced"
    _print(status, True)
    return 0


def cmd_sync(a) -> int:
    done = org.sync(org.load_registry(), workspace=Path(a.workspace).resolve() if a.workspace else None, only=a.repo)
    print(f"{len(done)} source manifest(s) refreshed. Rebuild with: python3 scripts/brain/brain.py build")
    return 0


def cmd_build(a) -> int:
    files, status = generate.outputs()
    if status["registry_errors"] or status["standard_errors"]:
        for e in status["registry_errors"] + status["standard_errors"]:
            print(f"error: {e}", file=sys.stderr)
        return 1
    changed = generate.write(files)
    print(f"brain built: {status['notes']} notes, {status['counts']['edges']} edges, {status['concepts']} concepts, "
          f"fingerprint {status['fingerprint']}; {len(changed)} file(s) changed")
    for p in changed:
        print(f"  {p}")
    return 0


def cmd_check(a) -> int:
    files, status = generate.outputs()
    errors = [f"registry: {e}" for e in status["registry_errors"]] + [f"standard: {e}" for e in status["standard_errors"]]
    errors += [f"{f['path']}:{f['line']}: {f['message']}" for f in build_vault().lint() if f["severity"] == "error"]
    for d in ("brain", "context", "notes"):
        for x in sorted((ROOT / d).rglob("*")) if (ROOT / d).exists() else []:
            if x.is_file() and x.suffix in (".md", ".json", ".html"):
                text = read_text(x)
                if scrub(text) != text:
                    errors.append(f"{rel(x)}: holds something that looks like a credential")
    stale = generate.stale(files)
    for e in errors:
        print(f"error: {e}")
    if stale:
        print(f"{'error' if a.strict else 'warning'}: the generated brain is stale ({len(stale)} file(s)); "
              "run: python3 scripts/brain/brain.py build")
        for p in stale[:20]:
            print(f"  {p}")
    print(f"brain check: {status['notes']} notes · fingerprint {status['fingerprint']} · {len(errors)} error(s) · "
          f"{'stale' if stale else 'fresh'} · lint {status['findings']}")
    return 1 if errors or (stale and a.strict) else 0


def cmd_lint(a) -> int:
    rows = build_vault().lint()
    if a.json:
        _print(rows, True)
    else:
        for f in rows:
            if a.all or f["severity"] != "info":
                print(f"{f['severity']:<7} {f['path']}:{f['line']} ({f['check']}) {f['message']}")
        print(f"{sum(f['severity'] == 'error' for f in rows)} error(s), "
              f"{sum(f['severity'] == 'warning' for f in rows)} warning(s), {sum(f['severity'] == 'info' for f in rows)} info")
    failing = {"error"} | ({"warning"} if a.strict else set())
    return 1 if any(f["severity"] in failing for f in rows) else 0


def save_note(title: str, body: str, tags: list[str] | None = None, sources: list[str] | None = None,
              notes_dir: Path = NOTES_DIR) -> Path:
    """File a note in README's format (scripts/context_engine/brain.py save_note)."""
    path = notes_dir / f"{slugify(title)}.md"
    if path.exists():
        raise ValueError(f"{rel(path) if path.is_relative_to(ROOT) else path} already exists: edit it instead")
    quoted = '"' + title.replace('"', "'") + '"' if re.search(r"[:#\[\]{}&*!|>'\"%@`,]", title) else title
    lines = ["---", f"title: {quoted}", "kind: note", "category: notes", "tags:", "  - brain/note"]
    lines += [f"  - {t}" for t in tags or []]
    if sources:
        lines += ["sources:"] + [f"  - {s}" for s in sources]
    lines += ["---", "", f"# {title}", "", scrub(body).strip()]
    if sources:
        lines += ["", "## Sources", ""] + [f"- [[{s[:-3] if s.endswith('.md') else s}]]" for s in sources]
    notes_dir.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def cmd_save(a) -> int:
    body = sys.stdin.read() if a.body == "-" else a.body.replace("\\n", "\n")
    try:
        path = save_note(a.title, body, a.tag, a.source)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"saved {rel(path)}; rebuild with: python3 scripts/brain/brain.py build")
    return 0


def self_test() -> int:
    import unittest

    suite = unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent), pattern="test_brain.py")
    return 0 if unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful() else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="brain.py", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true", help="run the unit tests and exit")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("hot", help="the hot cache: where to start")
    p.add_argument("--live", action="store_true", help="render from the working tree, not the committed file")
    p.set_defaults(fn=cmd_hot)
    p = sub.add_parser("query", help="rank notes for some words")
    p.add_argument("terms", nargs="+")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_query)
    p = sub.add_parser("note", help="one note: summary, links, backlinks")
    p.add_argument("target", help="a path, title or alias, as in a [[wikilink]]")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--body", action="store_true", help="also print the note's text")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_note)
    p = sub.add_parser("neighbours", aliases=["neighbors"], help="notes within N links, either direction")
    p.add_argument("target")
    p.add_argument("--depth", type=int, default=1)
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_neighbours)
    p = sub.add_parser("projects", aliases=["repos"], help="the org registry")
    p.add_argument("--check", action="store_true", help="validate _data/org/repos.yml and standard.yml")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_projects)
    p = sub.add_parser("facts", help="a repo's facts and profile (context/facts/<name>.json)")
    p.add_argument("name")
    p.set_defaults(fn=cmd_facts)
    p = sub.add_parser("pack", aliases=["brief"], help="the work order to read before contributing to a repo")
    p.add_argument("repo", help="registry name, owner/name, or hub name")
    p.add_argument("--task", default="", help="what the agent is about to do; pulls in the relevant notes")
    p.add_argument("--budget-tokens", type=int, default=None, help="trim to about this many tokens")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_pack)
    p = sub.add_parser("audit", help="member repos against _data/org/standard.yml")
    p.add_argument("repo", nargs="?")
    p.add_argument("--strict", action="store_true", help="exit 1 on any must-level gap")
    p.add_argument("--json", action="store_true", help="findings in README's survey shape")
    p.set_defaults(fn=cmd_audit)
    p = sub.add_parser("status", help="freshness, counts, and each source manifest's commit")
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("sync", help="refresh context/sources/ from the other member repos")
    p.add_argument("--workspace", help="a directory holding local checkouts (else: shallow clone over HTTPS)")
    p.add_argument("--repo", help="only this repo")
    p.set_defaults(fn=cmd_sync)
    p = sub.add_parser("build", help="rewrite brain/ and context/")
    p.set_defaults(fn=cmd_build)
    p = sub.add_parser("check", help="the CI gate: data valid, notes well-formed, no secrets, layer fresh")
    p.add_argument("--strict", action="store_true", help="a stale generated layer is an error")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("lint", help="vault health: dead links, orphans, note front matter")
    p.add_argument("--all", action="store_true", help="also print info-level findings")
    p.add_argument("--strict", action="store_true", help="warnings fail too")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_lint)
    p = sub.add_parser("save", help="file a hand-written note in notes/ (README's note format)")
    p.add_argument("title")
    p.add_argument("body", help="note text, or - to read it from stdin")
    p.add_argument("--tag", action="append", default=[], help="repeatable")
    p.add_argument("--source", action="append", default=[], help="a note path the answer came from")
    p.set_defaults(fn=cmd_save)

    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not getattr(a, "fn", None):
        ap.print_help()
        return 2
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
