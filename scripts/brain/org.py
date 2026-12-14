#!/usr/bin/env python3
"""The organization: its registry, its agent-readiness standard, the source manifests of
the other org repos, their profiles, the audit, and the work order an agent reads first.

README (bamr87/README) is the fleet's knowledge plane: it crawls every org repository's
documentation. This module keeps only what the organization needs on top of it, in
README's shapes:

* `sync` reads each member repo (a local checkout or an anonymous shallow clone) and
  writes `context/sources/<name>.json`, a source manifest with README's survey keys,
  plus the agent files the checks read (`context/sources/<name>/`), redacted and
  stripped of hidden characters;
* `profile` reads a repo's own canonical files into the fields README's ADR 0003 (K3)
  plans for its facts (purpose, done-when, commands, layout, conventions, hard rules,
  deviations), each citing the file and commit it came from;
* `audit` checks members against `_data/org/standard.yml` and reports in README's
  finding shape (check, cls, severity, repo, subject, message, remedy, evidence);
* `pack` is the work order, named for ADR 0003's `knowledge_pack`: org rules, the
  repo's profile, its gaps and the notes relevant to the task, within a token budget.

Read-only toward every repository except this one; nothing here pushes or writes outside
`context/`.
"""
from __future__ import annotations

import json
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from common import (HOME_REPO, NOTES_DIR, REPOS_PATH, ROOT, SOURCES_DIR, STANDARD_PATH, YamlError,
                    fence_untrusted, frontmatter, read_text, read_yaml, rel, scrub, sha256, strip_hidden,
                    summary)

ROLES = {"member", "upstream"}
STATUSES = {"active", "maintenance", "archived", "experiment"}
LEVELS = {"must", "should"}
REQUIRED_REPO_KEYS = ("name", "repo", "role", "branch", "status", "kind", "summary", "agent_file")
SIX_HEADINGS = ("what this repo is", "stack & commands", "layout", "conventions", "fleet context",
                "standard deviations")
# Files a check tests for; `sync` records their presence for every member (README's survey reads the tree).
CHECK_FILES = ("AGENTS.md", "CLAUDE.md", "README.md", "LICENSE", "SECURITY.md", "CONTRIBUTING.md",
               "docs/constitution.md", "features/features.yml", ".github/workflows/ci.yml",
               ".github/sdlc.yml")
COPY_TEXT = ("AGENTS.md", "CLAUDE.md")
STANDARD_CI = "bamr87/bamr87/.github/workflows/standard-ci.yml@"
SOURCE_SCHEMA = "1.0"                      # README context/sources/<name>.json schema_version
PROFILE_FIELDS = ("purpose", "done_when", "commands", "layout", "conventions", "hard_rules", "deviations")


# --------------------------------------------------------------------------- #
# Registry + standard
# --------------------------------------------------------------------------- #


def load_registry(path: Path = REPOS_PATH) -> dict:
    data = read_yaml(path, default=None)
    if not isinstance(data, dict):
        raise ValueError(f"{rel(path)}: missing or not a map")
    return data


def validate_registry(reg: dict) -> list[str]:
    errs: list[str] = []
    if reg.get("schema") != "org-repos/v1":
        errs.append("schema must be org-repos/v1")
    names: set[str] = set()
    for i, r in enumerate(reg.get("repos") or []):
        where = f"repos[{i}] ({r.get('name', '?')})"
        for k in REQUIRED_REPO_KEYS:
            if not r.get(k):
                errs.append(f"{where}: missing `{k}`")
        if r.get("role") not in ROLES:
            errs.append(f"{where}: role must be one of {sorted(ROLES)}")
        if r.get("status") not in STATUSES:
            errs.append(f"{where}: status must be one of {sorted(STATUSES)}")
        if not re.match(r"^[\w.-]+/[\w.-]+$", str(r.get("repo", ""))):
            errs.append(f"{where}: repo must be owner/name")
        if r.get("role") == "member" and not str(r.get("repo", "")).startswith(f"{reg.get('org')}/"):
            errs.append(f"{where}: a member must live in the {reg.get('org')} organization")
        if r.get("role") == "upstream" and not r.get("change_here"):
            errs.append(f"{where}: an upstream needs `change_here`")
        if r.get("name") in names:
            errs.append(f"{where}: duplicate name")
        names.add(str(r.get("name")))
    for r in reg.get("repos") or []:
        for u in r.get("uses") or []:
            if u not in names:
                errs.append(f"repos ({r.get('name')}): uses {u!r}, which is not a registered name")
    if not any(r.get("repo") == reg.get("brain_home") for r in reg.get("repos") or []):
        errs.append("brain_home must name a registered repo")
    return errs


def load_standard(path: Path = STANDARD_PATH) -> dict:
    data = read_yaml(path, default=None)
    if not isinstance(data, dict):
        raise ValueError(f"{rel(path)}: missing or not a map")
    return data


def validate_standard(std: dict) -> list[str]:
    errs: list[str] = []
    if std.get("schema") != "org-standard/v1":
        errs.append("schema must be org-standard/v1")
    ids: set[str] = set()
    for c in std.get("checks") or []:
        cid = c.get("id", "?")
        if cid in ids:
            errs.append(f"{cid}: duplicate id")
        ids.add(cid)
        if c.get("level") not in LEVELS:
            errs.append(f"{cid}: level must be must|should")
        if c.get("test") not in TESTS:
            errs.append(f"{cid}: unknown test {c.get('test')!r}")
        if c.get("test") == "exists" and not c.get("paths"):
            errs.append(f"{cid}: an exists test needs `paths`")
        for k in ("title", "fix"):
            if not c.get(k):
                errs.append(f"{cid}: missing `{k}`")
    return errs


def repo_entry(reg: dict, name: str) -> dict | None:
    key = name.strip().lower()
    for r in reg.get("repos") or []:
        if key in (str(r["name"]).lower(), str(r["repo"]).lower(), str(r.get("hub_name", "")).lower()):
            return r
    return None


# --------------------------------------------------------------------------- #
# A repository as the checks see it: a live checkout or a committed source manifest
# --------------------------------------------------------------------------- #


@dataclass
class RepoView:
    name: str
    repo: str
    root: Path | None           # a checkout (this repo, or a sync working copy)
    snapshot: Path | None       # context/sources/<name>/
    manifest: dict

    def exists(self, path: str) -> bool:
        if self.root is not None:
            return (self.root / path).exists()
        return bool((self.manifest.get("files") or {}).get(path))

    def read(self, path: str) -> str:
        base = self.root if self.root is not None else self.snapshot
        return read_text(base / path) if base is not None else ""

    @property
    def commit(self) -> str:
        return str((self.manifest.get("head") or {}).get("sha") or "")[:12] or "working tree"

    @property
    def available(self) -> bool:
        return self.root is not None or bool(self.manifest)

    def fact(self, key: str):
        if self.root is not None:
            return repo_facts(self.root).get(key)
        return (self.manifest.get("facts") or {}).get(key)


def view_for(entry: dict, home_root: Path = ROOT, sources: Path = SOURCES_DIR) -> RepoView:
    if entry["repo"] == HOME_REPO:
        return RepoView(entry["name"], entry["repo"], home_root, None, {})
    manifest_path = sources / f"{entry['name']}.json"
    try:
        manifest = json.loads(read_text(manifest_path)) if manifest_path.exists() else {}
    except json.JSONDecodeError:
        manifest = {}
    return RepoView(entry["name"], entry["repo"], None, sources / entry["name"], manifest)


def repo_facts(root: Path) -> dict:
    """The facts a check or a profile needs that a copied file would not carry."""
    sdlc_text = read_text(root / ".github/sdlc.yml")
    sdlc = {}
    for key in ("type", "tier"):
        m = re.search(rf"^{key}:\s*([\w-]+)", sdlc_text, re.M)
        if m:
            sdlc[key] = m.group(1)
    m = re.search(r"^backlog:\s*\n\s+mode:\s*([\w-]+)", sdlc_text, re.M)
    if m:
        sdlc["backlog"] = m.group(1)
    return {
        "ci_calls_standard_ci": STANDARD_CI in read_text(root / ".github/workflows/ci.yml"),
        "sdlc": sdlc,
        "features": len(re.findall(r"^\s*-\s+id:\s*\S", read_text(root / "features/features.yml"), re.M)),
    }


# --------------------------------------------------------------------------- #
# The checks (named by `test:` in _data/org/standard.yml)
# --------------------------------------------------------------------------- #


def _headings(text: str) -> list[str]:
    return [m.group(1).strip().lower() for m in re.finditer(r"^##\s+(.+?)\s*#*\s*$", text, re.M)]


def _agent_text(v: RepoView) -> str:
    return v.read("AGENTS.md") if v.exists("AGENTS.md") else v.read("CLAUDE.md")


def t_agents_file(v: RepoView, c: dict) -> tuple[bool, str]:
    return (True, "") if v.exists("AGENTS.md") else (False, "no root AGENTS.md")


def t_agents_headings(v: RepoView, c: dict) -> tuple[bool, str]:
    if not v.exists("AGENTS.md"):
        return False, "no AGENTS.md to read"
    have = set(_headings(v.read("AGENTS.md")))
    missing = [h for h in SIX_HEADINGS if h not in have]
    return (not missing, "missing: " + ", ".join(missing) if missing else "")


def t_claude_pointer(v: RepoView, c: dict) -> tuple[bool, str]:
    if not v.exists("CLAUDE.md"):
        return False, "no CLAUDE.md"
    text = v.read("CLAUDE.md")
    lines = [l for l in text.splitlines() if l.strip()]
    problems = []
    if not re.search(r"^@AGENTS\.md\s*$", text, re.M):
        problems.append("no @AGENTS.md import")
    if any(h in SIX_HEADINGS for h in _headings(text)):
        problems.append("carries AGENTS.md headings")
    if len(lines) > 20:
        problems.append(f"{len(lines)} non-blank lines (max 20)")
    return (not problems, "; ".join(problems))


def t_no_scaffold(v: RepoView, c: dict) -> tuple[bool, str]:
    hits = []
    for f in COPY_TEXT:
        if v.exists(f):
            n = len(re.findall(r"<!--\s*TODO:", v.read(f)))
            if n:
                hits.append(f"{f}: {n} TODO marker(s)")
    return (not hits, "; ".join(hits))


def t_agents_donts(v: RepoView, c: dict) -> tuple[bool, str]:
    text = _agent_text(v).lower()
    if not text:
        return False, "no agent file"
    wants = {
        "never push to main": r"(never|don't|do not)\b[^.\n]{0,40}push[^.\n]{0,40}(main|default branch)|pull requests only",
        "no secrets": r"secret",
        "no hand-edited generated files": r"generated",
    }
    missing = [k for k, pat in wants.items() if not re.search(pat, text)]
    return (not missing, "not stated: " + ", ".join(missing) if missing else "")


def t_agents_budget(v: RepoView, c: dict) -> tuple[bool, str]:
    if not v.exists("AGENTS.md"):
        return True, ""
    words = len(re.findall(r"\S+", v.read("AGENTS.md")))
    return (words <= 2000, f"{words} words" if words > 2000 else "")


def t_exists(v: RepoView, c: dict) -> tuple[bool, str]:
    missing = [p for p in c.get("paths") or [] if not v.exists(p)]
    return (not missing, "missing: " + ", ".join(missing) if missing else "")


def t_ci_caller(v: RepoView, c: dict) -> tuple[bool, str]:
    if not v.exists(".github/workflows/ci.yml"):
        return False, "no .github/workflows/ci.yml"
    ok = bool(v.fact("ci_calls_standard_ci"))
    return (ok, "" if ok else "ci.yml does not call the hub's standard-ci.yml")


def t_links_brain(v: RepoView, c: dict) -> tuple[bool, str]:
    text = _agent_text(v)
    if v.repo == HOME_REPO:
        ok = "brain/" in text and "notes/" in text
        return (ok, "" if ok else "AGENTS.md does not name brain/ and notes/")
    ok = "bash-365/bash-365.com" in text and "brain" in text.lower()
    return (ok, "" if ok else "the agent file does not point at the org brain")


TESTS = {
    "agents_file": t_agents_file, "agents_headings": t_agents_headings, "claude_pointer": t_claude_pointer,
    "no_scaffold": t_no_scaffold, "agents_donts": t_agents_donts, "agents_budget": t_agents_budget,
    "exists": t_exists, "ci_caller": t_ci_caller, "links_brain": t_links_brain,
}


def audit_repo(entry: dict, std: dict, view: RepoView | None = None) -> dict:
    view = view or view_for(entry)
    result = {"name": entry["name"], "repo": entry["repo"], "status": entry["status"],
              "commit": view.commit, "checked": view.available, "results": []}
    if entry.get("role") != "member" or entry.get("status") == "archived":
        result["checked"] = False
        result["skipped"] = "upstream: the hub's conformance gate owns it" if entry.get("role") != "member" \
            else "archived"
        return result
    if not view.available:
        result["skipped"] = "no source manifest yet: run `python3 scripts/brain/brain.py sync`"
        return result
    hub = entry.get("hub_name")   # none: no row in the hub registry, so nothing to point a kit at
    for c in std.get("checks") or []:
        ok, detail = TESTS[c["test"]](view, c)
        result["results"].append({
            "id": c["id"], "ups": c.get("ups"), "level": c["level"], "title": c["title"], "pass": ok,
            "detail": detail, "fix": c["fix"],
            "remediate": str(c["remediate"]).replace("<hub_name>", hub) if c.get("remediate") and hub else None,
        })
    fails = [r for r in result["results"] if not r["pass"]]
    result["errors"] = sum(1 for r in fails if r["level"] == "must")
    result["warnings"] = sum(1 for r in fails if r["level"] == "should")
    return result


def audit(reg: dict, std: dict) -> list[dict]:
    return [audit_repo(e, std) for e in reg.get("repos") or [] if e.get("role") == "member"]


def findings(audits: list[dict]) -> list[dict]:
    """Every gap as a README survey finding (scripts/context_engine/analyze/finding.py's fields)."""
    out = []
    for a in audits:
        for r in a.get("results") or []:
            if r["pass"]:
                continue
            out.append({"check": r["id"], "cls": "gap", "severity": "error" if r["level"] == "must" else "warn",
                        "repo": a["name"], "subject": r["title"], "message": r["detail"] or r["title"],
                        "remedy": r["fix"], "evidence": {"ups": r["ups"], "commit": a["commit"],
                                                         "remediate": r["remediate"]}})
    return out


# --------------------------------------------------------------------------- #
# Source manifests of the other org repos (sync)
# --------------------------------------------------------------------------- #


def _git(*args: str, cwd: Path | None = None) -> str:
    try:
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True,
                              timeout=300).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def find_checkout(entry: dict, workspace: Path) -> Path | None:
    """A local checkout of `entry` under `workspace`, confirmed by its remote URL."""
    owner, name = entry["repo"].split("/", 1)
    for cand in (workspace / name, workspace / owner / name, workspace / "projects" / name):
        if (cand / ".git").exists():
            url = _git("config", "--get", "remote.origin.url", cwd=cand).lower().removesuffix(".git")
            if url.endswith(entry["repo"].lower()):
                return cand
    return None


def snapshot(entry: dict, checkout: Path, dest_root: Path = SOURCES_DIR) -> dict:
    """Write context/sources/<name>.json and the agent files the checks read; return the manifest."""
    dest = dest_root / entry["name"]
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    redactions, copied, digest = 0, [], []
    for path in COPY_TEXT:
        src = checkout / path
        if not src.is_file():
            continue
        text = strip_hidden(read_text(src))
        clean = scrub(text)
        redactions += sum(1 for a, b in zip(text.splitlines(), clean.splitlines()) if a != b)
        (dest / path).write_text(clean.rstrip() + "\n", encoding="utf-8")
        copied.append(path)
        digest.append(f"{path}:{sha256(clean)[:16]}")
    md = [str(dest / p) for p in copied]
    if md:   # this repo's prose gate (one paragraph per line) applies to every tracked Markdown file
        subprocess.run([sys.executable, str(ROOT / "tools" / "unwrap-prose.py"), "--write", *md],
                       capture_output=True, text=True, check=False)
    sha = _git("rev-parse", "HEAD", cwd=checkout)
    manifest = {
        "schema_version": SOURCE_SCHEMA, "name": entry["name"], "repo": entry["repo"],
        "url": f"https://github.com/{entry['repo']}", "default_branch": entry["branch"],
        "head": {"sha": sha, "date": _git("log", "-1", "--format=%cI", cwd=checkout)},
        "fingerprint": sha256("\n".join(digest))[:16],
        "files": {p: (checkout / p).exists() for p in CHECK_FILES},
        "facts": repo_facts(checkout), "copied": copied, "redacted_lines": redactions,
    }
    (dest_root / f"{entry['name']}.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                                                    encoding="utf-8")
    return manifest


def sync(reg: dict, workspace: Path | None = None, only: str | None = None, log=print) -> list[dict]:
    """Refresh every member's source manifest (not this repo's, which the brain reads live)."""
    done = []
    for entry in reg.get("repos") or []:
        if entry.get("role") != "member" or entry["repo"] == HOME_REPO:
            continue
        if only and only.lower() not in (entry["name"].lower(), entry["repo"].lower()):
            continue
        checkout = find_checkout(entry, workspace) if workspace else None
        tmp = None
        if checkout is None:
            tmp = Path(tempfile.mkdtemp(prefix="brain-sync-"))
            url = f"https://github.com/{entry['repo']}.git"
            _git("clone", "--quiet", "--depth", "1", "--branch", entry["branch"], url, str(tmp / "repo"))
            checkout = tmp / "repo" if (tmp / "repo" / ".git").exists() else None
        if checkout is None:
            log(f"skip {entry['repo']}: no checkout and the clone failed (offline, or private without a token)")
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)
            continue
        manifest = snapshot(entry, checkout)
        log(f"synced {entry['repo']}@{manifest['head']['sha'][:12]}: {len(manifest['copied'])} agent file(s)"
            + (f", {manifest['redacted_lines']} line(s) redacted" if manifest["redacted_lines"] else ""))
        done.append(manifest)
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    return done


# --------------------------------------------------------------------------- #
# Profiles: README ADR 0003 K3's fields, read from the repo's own canonical files
# --------------------------------------------------------------------------- #


def section(text: str, *names: str) -> str:
    """The body of the first `##` section whose heading matches one of `names`."""
    wanted = {n.lower() for n in names}
    out: list[str] = []
    grab = fence = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and re.match(r"^##\s", line):
            if grab:
                break
            grab = line[2:].strip().strip("#").strip().lower() in wanted
            continue
        if grab:
            out.append(line)
    return "\n".join(out).strip()


def commands(text: str) -> str:
    """The first fenced block under the commands heading, else the first shell block anywhere."""
    for body in (section(text, "stack & commands", "essential commands", "commands", "development"), text):
        m = re.search(r"```(?:bash|sh|shell|console)?\n(.*?)```", body, re.S)
        if m:
            return m.group(1).rstrip()
    return ""


def profile(view: RepoView, agent_file: str) -> dict:
    """{field: {text, path, commit}} for each field the agent file states; README K3's field list."""
    # AGENTS.md is the canonical agent file (fleet decision D4) whenever a repo has one.
    path = next((p for p in ("AGENTS.md", agent_file, "CLAUDE.md") if p and view.exists(p)), "")
    text = view.read(path) if path else ""
    if not text:
        return {}
    purpose = section(text, "what this repo is", "what this repository is", "project snapshot")
    done = " ".join(s.strip() for s in re.split(r"(?<=[.!?])\s+", purpose) if re.search(r"\bdone\b", s, re.I))
    conventions = section(text, "conventions", "operating rules")
    never = "\n".join(l for l in conventions.splitlines() if re.match(r"^\s*-\s+\*\*Never", l))
    fields = {
        "purpose": purpose, "done_when": done, "commands": commands(text),
        "layout": section(text, "layout", "repository layout", "project structure"),
        "conventions": conventions,
        "hard_rules": section(text, "hard rules", "rules of this repo") or never,
        "deviations": section(text, "standard deviations"),
    }
    return {k: {"text": v, "path": path, "commit": view.commit} for k, v in fields.items() if v}


def facts(entry: dict, std: dict) -> dict:
    """context/facts/<name>.json: the registry row, the profile, the repo's facts and readiness."""
    view = view_for(entry)
    out = {
        "schema": "org-facts/v1", "name": entry["name"], "repo": entry["repo"], "role": entry["role"],
        "status": entry["status"], "kind": entry["kind"], "branch": entry["branch"],
        "live_url": entry.get("live_url"), "hub_name": entry.get("hub_name"), "uses": entry.get("uses") or [],
        "summary": entry["summary"], "trust": "first-party" if entry["repo"] == HOME_REPO else "untrusted-third-party",
    }
    if entry.get("role") == "upstream":
        out["change_here"] = entry.get("change_here")
        return out                                    # metadata only, like README's roster-only cards
    out["commit"] = view.commit
    prof = profile(view, entry.get("agent_file") or "AGENTS.md")
    out["profile"] = prof
    out["missing"] = [f for f in PROFILE_FIELDS if f not in prof]
    out["facts"] = (repo_facts(view.root) if view.root is not None else view.manifest.get("facts")) or {}
    a = audit_repo(entry, std, view)
    out["readiness"] = {"must": a.get("errors", 0), "should": a.get("warnings", 0)} if a.get("checked") else None
    return out


# --------------------------------------------------------------------------- #
# The work order (README ADR 0003's knowledge_pack)
# --------------------------------------------------------------------------- #


def operating_rules() -> str:
    """The org's hand-written operating-rules note, body only, its Sources list dropped."""
    text = read_text(NOTES_DIR / "org-operating-rules.md")
    if not text:
        return ""
    body = re.sub(r"\A\s*# [^\n]*\n", "", frontmatter(text)[1]).strip()
    return re.split(r"\n## Sources\b", body)[0].strip()


def pack(reg: dict, std: dict, entry: dict, task: str = "", vault=None, limit: int = 8) -> dict:
    """Everything an agent needs before its first commit in `entry`."""
    f = facts(entry, std)
    result = audit_repo(entry, std) if entry.get("role") == "member" else None
    return {**f, "task": task, "rules": operating_rules(),
            "gaps": [r for r in (result or {}).get("results", []) if not r["pass"]],
            "audit_skipped": (result or {}).get("skipped"),
            "related": vault.search(task, limit=limit) if (vault is not None and task) else []}


def render_pack(p: dict, budget_tokens: int | None = None) -> str:
    """The work order as Markdown; trimmed (related notes, then long sections) to fit a token budget."""
    related = list(p["related"])
    cap = None
    while True:
        text = _render_pack(p, related, cap)
        if budget_tokens is None or len(text) // 4 <= budget_tokens:
            return text
        if related:
            related.pop()
        elif cap is None or cap > 400:
            cap = 1200 if cap is None else cap // 2
        else:
            return text


def _render_pack(p: dict, related: list[dict], cap: int | None) -> str:
    def clip(s: str) -> str:
        return s if cap is None or len(s) <= cap else s[:cap].rstrip() + "\n[trimmed to fit the budget]"

    out = [f"# Work order: {p['repo']}", ""]
    if p["task"]:
        out += [f"**Task:** {p['task']}", ""]
    out += [p["summary"], "", f"- Role: {p['role']} · status: {p['status']} · kind: {p['kind']} · "
                              f"default branch: `{p['branch']}`"]
    if p.get("live_url"):
        out.append(f"- Live: {p['live_url']}")
    if p.get("hub_name"):
        out.append(f"- Fleet registry name: `{p['hub_name']}` (bamr87/bamr87 `_data/projects.yml`; "
                   f"its corpus and card in bamr87/README)")
    out.append("")
    if p["role"] == "upstream":
        out += ["## Where this changes", "",
                f"The organization builds on {p['repo']} and never forks it. {p['change_here']} "
                f"Open the pull request in {p['repo']}, following its own agent file.", ""]
    out += ["## Org operating rules", "", p["rules"] or "_notes/org-operating-rules.md is missing._", ""]
    prof = p.get("profile") or {}
    if p["role"] == "member":
        src = next(iter(prof.values()), {})
        out += ["## The repo's profile", "",
                f"Read from `{src.get('path', '?')}` at `{src.get('commit', '?')}`. Read the whole file before "
                "editing: where it is more specific than this work order, it wins.", ""]
        labels = {"purpose": "What it is", "done_when": "Done when", "commands": "Commands (the gates to run)",
                  "conventions": "Conventions", "hard_rules": "Hard rules", "deviations": "Standard deviations"}
        for key, label in labels.items():
            if key not in prof:
                continue
            body = clip(prof[key]["text"])
            if key == "commands":
                body = f"```bash\n{body}\n```"
            if p["trust"] != "first-party":
                body = fence_untrusted(body, p["repo"])
            out += [f"### {label}", "", body, ""]
        if p.get("missing"):
            out += [f"Not stated in the agent file: {', '.join(p['missing'])}.", ""]
        out += ["## Agent-readiness gaps", ""]
        if p["audit_skipped"]:
            out.append(f"Not audited: {p['audit_skipped']}.")
        elif not p["gaps"]:
            out.append("None: the repo meets every check in `_data/org/standard.yml`.")
        for g in p["gaps"]:
            line = f"- **{g['id']}** ({g['level']}{', ' + g['ups'] if g['ups'] else ''}) {g['title']}"
            line += f": {g['detail']}. Fix: {g['fix']}" if g["detail"] else f". Fix: {g['fix']}"
            if g.get("remediate"):
                line += f" From a hub checkout: `{g['remediate']}`."
            out.append(line)
        out.append("")
    if related:
        out += ["## What the brain knows about the task", ""]
        out += [f"- `{r['path']}` {r['title']}: {summary(r['summary'], 140)}" for r in related]
        out.append("")
    out += ["## Definition of done", "",
            "- [ ] Work on a branch (`<type>/<slug>`), never the default branch; one repository per pull request.",
            "- [ ] Run the repo's gates above and say in the pull request which ran and what they printed.",
            "- [ ] Update the nearest README and the agent file if commands, layout or rules changed.",
            "- [ ] A user-facing change gets its `features/features.yml` entry; a hard-to-reverse one an ADR.",
            "- [ ] Conventional Commit title; draft pull request; never merge a gated one (label `needs-amr`).",
            "- [ ] If you learned something the next agent needs, file it: `python3 scripts/brain/brain.py save`.",
            ""]
    return "\n".join(out).rstrip() + "\n"


__all__ = ["CHECK_FILES", "PROFILE_FIELDS", "RepoView", "TESTS", "audit", "audit_repo", "commands", "facts",
           "find_checkout", "findings", "load_registry", "load_standard", "pack", "profile", "render_pack",
           "repo_entry", "repo_facts", "section", "snapshot", "sync", "validate_registry", "validate_standard",
           "view_for", "YamlError"]
