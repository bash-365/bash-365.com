#!/usr/bin/env python3
"""The vault: this repository, read in place as one linked knowledge base.

The single definition of what a note is and what a link points at, after the
README context engine's `vault.py` (bamr87/README): the same note fields
(path, title, project, kind, tags, aliases, permalink, summary, words,
source_url), the same resolution (a wikilink by path, title or alias), and the
same graph (`context/vault/graph.json`: nodes, `[source, target]` edges and
the unresolved targets, schema 1.0). The generator, the CLI, the work order
and the MCP server all resolve links here, so every surface sees one graph.

What is a note follows README's `collect:` rule: every git-tracked Markdown
file that is not excluded, or is excluded but claimed back by `include`.

The site links three ways and all three resolve: `[[Page Title]]` wikilinks
(by title or alias), Markdown links (a relative path, a site permalink such as
`/services/erp/`, or the site's own absolute URL) and Liquid `{% link %}`
tags. External links are counted, never followed. `lint` observes; it fixes
nothing.
"""
from __future__ import annotations

import json
import posixpath
import re
import subprocess
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote, urlparse

from common import (CONFIG_PATH, GRAPH_SCHEMA_VERSION, HOME_NAME, HOME_REPO, ROOT, as_list,
                    frontmatter, norm, read_text, read_yaml, rel, sha256, summary, tokens)

WIKILINK = re.compile(r"(!?)\[\[([^\[\]\n]+?)\]\]")
MD_LINK = re.compile(r"(?<!!)\[([^\[\]\n]*)\]\(\s*<?([^()\s>]+(?:\([^()\s]*\)[^()\s>]*)*)>?(?:\s+\"[^\"]*\")?\s*\)")
LIQUID_LINK = re.compile(r"\{%-?\s*link\s+([^\s%]+)\s*-?%\}")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
LIQUID = re.compile(r"\{\{.*?\}\}|\{%.*?%\}")
DATE_PREFIX = re.compile(r"^(\d{4}-\d{2}-\d{2})-")
SITE_HOSTS = {"bash-365.com", "www.bash-365.com"}
ASSET_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".pdf", ".json", ".txt", ".xml",
             ".css", ".js", ".ico", ".mp4", ".webm", ".zip", ".csv", ".yml", ".yaml"}
GITHUB_BLOB = re.compile(r"^/bash-365/bash-365\.com/(?:blob|tree)/[^/]+/(.+)$")
SOURCE_BASE = f"https://github.com/{HOME_REPO}/blob/main/"


@dataclass
class Link:
    raw: str
    style: str          # wiki | md | liquid
    line: int
    target: str | None = None   # resolved note path
    kind: str = "internal"      # internal | external | site | asset | repo-file


@dataclass
class Note:
    path: str
    kind: str
    title: str
    summary: str
    tags: list[str]
    date: str
    aliases: list[str]
    permalink: str | None
    words: int
    body: str
    project: str = HOME_NAME
    repo: str = HOME_REPO
    links: list[Link] = field(default_factory=list)

    @property
    def source_url(self) -> str:
        return SOURCE_BASE + self.path


# --------------------------------------------------------------------------- #
# Selection: README's collect rules
# --------------------------------------------------------------------------- #


def glob_regex(pattern: str) -> re.Pattern:
    """A path glob as README's navigator reads it: `*` within one segment, `**` across segments."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


class GlobSet:
    def __init__(self, patterns):
        self.patterns = [str(p) for p in patterns or []]
        self._res = [glob_regex(p) for p in self.patterns]

    def match(self, path: str) -> str | None:
        for pattern, rx in zip(self.patterns, self._res):
            if rx.match(path):
                return pattern
        return None


def load_config() -> dict:
    cfg = read_yaml(CONFIG_PATH, default={}) or {}
    if cfg.get("schema") != "org-brain/v2":
        raise ValueError(f"{rel(CONFIG_PATH)}: schema must be org-brain/v2")
    return cfg


def tracked_markdown(root: Path = ROOT) -> list[str]:
    """Every git-tracked Markdown file (README collects tracked files only); a plain walk outside git."""
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--", "*.md"], cwd=root, check=True,
                             capture_output=True, text=True, timeout=60).stdout
        files = sorted(p for p in out.split("\0") if p and (root / p).is_file())
        if files:
            return files
    except (OSError, subprocess.SubprocessError):
        pass
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*.md")
                  if p.is_file() and ".git" not in p.parts)


def collected(path: str, exclude: GlobSet, include: GlobSet) -> bool:
    """README's rule: collected unless excluded, and an excluded path comes back when included."""
    return exclude.match(path) is None or include.match(path) is not None


def discover(cfg: dict, root: Path = ROOT) -> list[tuple[str, str]]:
    """(path, kind) for every note, sorted by path."""
    rules = cfg.get("collect") or {}
    exclude, include = GlobSet(rules.get("exclude")), GlobSet(rules.get("include"))
    kinds = [(glob_regex(str(k["glob"])), str(k["kind"])) for k in cfg.get("kinds") or []]
    out = []
    for path in tracked_markdown(root):
        if not collected(path, exclude, include):
            continue
        kind = next((k for rx, k in kinds if rx.match(path)), "doc")
        out.append((path, kind))
    return out


# --------------------------------------------------------------------------- #
# Reading a note
# --------------------------------------------------------------------------- #


def mask_code(body: str) -> str:
    """Blank out fenced and inline code (and comments) but keep line numbers."""
    out, fence = [], None
    for line in body.split("\n"):
        m = FENCE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            out.append("")
            continue
        if m:
            fence = m.group(1)
            out.append("")
            continue
        out.append(INLINE_CODE.sub(lambda x: " " * len(x.group(0)), line))
    text = "\n".join(out)
    return HTML_COMMENT.sub(lambda x: "\n" * x.group(0).count("\n"), text)


def _first_heading(body: str) -> str:
    for line in mask_code(body).split("\n"):
        if line.startswith("# "):
            return line[2:].strip().strip("#").strip()
    return ""


def _first_paragraph(body: str) -> str:
    """The opening paragraph; a leading `>` summary line (the fleet's docs convention) counts."""
    buf: list[str] = []
    for line in mask_code(body).split("\n"):
        s = line.strip()
        if not s:
            if buf:
                break
            continue
        if s.startswith(("#", "|", "<", "{%", "---", "![", "- [", "```", "[!", "**Status")):
            if buf:
                break
            continue
        buf.append(s.lstrip("> ").strip())
    text = LIQUID.sub("", " ".join(buf))
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]*)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[*_`]", "", text).strip()


def _site_path(url: str) -> str:
    p = unquote(url.split("#", 1)[0].split("?", 1)[0])
    if not p.startswith("/"):
        p = "/" + p
    p = re.sub(r"/index\.html?$", "/", p)
    if not posixpath.splitext(p)[1] and not p.endswith("/"):
        p += "/"
    return p


def _permalink(path: str, kind: str, fm: dict) -> str | None:
    if fm.get("permalink"):
        return _site_path(str(fm["permalink"]))
    stem = Path(path).stem
    cats = as_list(fm.get("categories"))
    if kind == "page":
        return "/" if stem == "index" else f"/{stem}/"
    if kind == "toolkit" and cats:
        return f"/tools/{cats[0]}/{stem}/"
    if kind == "case-study":
        return f"/case-studies/{stem}/"
    if kind == "service":
        return "/services/" + "".join(f"{c}/" for c in cats) + f"{stem}/"
    return None


def parse_note(path: str, kind: str, text: str) -> Note:
    fm, body, start = frontmatter(text)
    stem = Path(path).stem
    title = str(fm.get("title") or "").strip()
    aliases = as_list(fm.get("aliases"))
    if kind in ("skill", "agent") and fm.get("name"):
        aliases.append(str(fm["name"]))
        title = title or str(fm["name"])
    if kind == "command":
        title = title or f"/{stem}"
    title = title or _first_heading(body) or re.sub(r"\.(prompt|instructions)$", "", stem).replace("-", " ")
    if fm.get("slug"):
        aliases.append(str(fm["slug"]))
    text_summary = str(fm.get("description") or fm.get("excerpt") or "").strip() or _first_paragraph(body)
    date = str(fm.get("lastmod") or fm.get("date") or "")[:10]
    if not re.match(r"\d{4}-\d{2}-\d{2}$", date):
        m = DATE_PREFIX.match(Path(path).name)
        date = m.group(1) if m else ""
    tags = sorted({t.lower() for t in as_list(fm.get("tags")) + as_list(fm.get("categories"))})
    note = Note(path=path, kind=kind, title=title, summary=summary(text_summary), tags=tags, date=date,
                aliases=sorted(set(a for a in aliases if a)), permalink=_permalink(path, kind, fm),
                words=len(re.findall(r"\w+", mask_code(body))), body=body)
    note.links = extract_links(body, start)
    return note


def extract_links(body: str, start_line: int = 1) -> list[Link]:
    """Every link, in source order."""
    links: list[Link] = []
    for n, line in enumerate(mask_code(body).split("\n"), start_line):
        found: list[tuple[int, Link]] = []
        for m in WIKILINK.finditer(line):
            if m.group(1) != "!":
                found.append((m.start(), Link(raw=m.group(2).replace("\\|", "|"), style="wiki", line=n)))
        for m in MD_LINK.finditer(line):
            found.append((m.start(), Link(raw=m.group(2), style="md", line=n)))
        for m in LIQUID_LINK.finditer(line):
            found.append((m.start(), Link(raw=m.group(1), style="liquid", line=n)))
        links.extend(link for _, link in sorted(found, key=lambda x: x[0]))
    return links


# --------------------------------------------------------------------------- #
# The vault and its resolver
# --------------------------------------------------------------------------- #


class Vault:
    """Every note, the resolver, and the link graph built from them."""

    def __init__(self, notes: list[Note], root: Path = ROOT):
        self.root = root
        self.notes = {n.path: n for n in notes}
        self.by_title: dict[str, list[str]] = defaultdict(list)
        self.by_alias: dict[str, list[str]] = defaultdict(list)
        self.by_stem: dict[str, list[str]] = defaultdict(list)
        self.by_permalink: dict[str, str] = {}
        for n in notes:
            self.by_title[norm(n.title)].append(n.path)
            for a in n.aliases:
                self.by_alias[norm(a)].append(n.path)
            stem = Path(n.path).parent.name if n.path.endswith("SKILL.md") else Path(n.path).stem
            self.by_stem[norm(stem)].append(n.path)
            if n.permalink:
                self.by_permalink.setdefault(n.permalink, n.path)
        for n in notes:
            for link in n.links:
                self.resolve(link, n)
        self.backlinks: dict[str, set[str]] = defaultdict(set)
        for n in notes:
            for link in n.links:
                if link.target and link.target != n.path:
                    self.backlinks[link.target].add(n.path)

    # -- resolution --------------------------------------------------------- #

    def _by_path(self, path: str) -> str | None:
        path = posixpath.normpath(path)
        while path.startswith("./"):
            path = path[2:]
        path = "" if path == "." else path.lstrip("/")
        for cand in (path, path + ".md", posixpath.join(path, "README.md"), posixpath.join(path, "index.md")):
            if cand in self.notes:
                return cand
        return None

    def lookup(self, target: str) -> str | None:
        """Resolve a bare name the way a wikilink does: path, then title, alias, file stem."""
        t = target.split("|", 1)[0].split("#", 1)[0].strip()
        if not t:
            return None
        hit = self._by_path(t)
        if hit:
            return hit
        key = norm(t)
        for table in (self.by_title, self.by_alias, self.by_stem):
            if table.get(key):
                return sorted(table[key])[0]
        return None

    def resolve(self, link: Link, src: Note) -> None:
        raw = link.raw.strip()
        if link.style == "wiki":
            link.target = self.lookup(raw)
            return
        if link.style == "liquid":
            link.target = self._by_path(raw)
            return
        parsed = urlparse(raw)
        if parsed.scheme in ("mailto", "tel", "javascript", "data"):
            link.kind = "external"
            return
        if parsed.scheme in ("http", "https"):
            host = (parsed.hostname or "").lower()
            if host in SITE_HOSTS:
                raw = parsed.path or "/"
            elif host == "github.com" and GITHUB_BLOB.match(parsed.path):
                path = GITHUB_BLOB.match(parsed.path).group(1)
                link.target = self._by_path(path)
                if link.target is None and (self.root / path).exists():
                    link.kind = "repo-file"
                return
            else:
                link.kind = "external"
                return
        if raw.startswith("#") or not raw:
            link.kind = "external"
            return
        if raw.startswith("/"):
            site = _site_path(raw)
            if posixpath.splitext(site)[1].lower() in ASSET_EXT:
                link.kind = "asset"
                return
            link.kind = "site"
            link.target = self.by_permalink.get(site)
            return
        path = unquote(raw.split("#", 1)[0].split("?", 1)[0])
        if posixpath.splitext(path)[1].lower() in ASSET_EXT:
            link.kind = "asset"
            return
        joined = posixpath.normpath(posixpath.join(posixpath.dirname(src.path), path))
        if joined.startswith(".."):
            link.kind = "external"
            return
        link.target = self._by_path(joined)
        if link.target is None and (self.root / joined).exists():
            link.kind = "repo-file"   # a real file or directory that is not a note

    def unresolved(self, path: str) -> list[str]:
        """Internal link targets that point at no note (README's `unresolved`)."""
        return [l.raw for l in self.notes[path].links if not l.target and l.kind == "internal"]

    # -- graph queries ------------------------------------------------------ #

    def outlinks(self, path: str) -> list[str]:
        return sorted({l.target for l in self.notes[path].links if l.target and l.target != path})

    def neighbours(self, path: str, depth: int = 1) -> dict[str, int]:
        """Notes within `depth` links of `path`, either direction: {path: distance}."""
        seen = {path: 0}
        queue = deque([path])
        while queue:
            cur = queue.popleft()
            if seen[cur] >= depth:
                continue
            for nxt in set(self.outlinks(cur)) | self.backlinks.get(cur, set()):
                if nxt not in seen:
                    seen[nxt] = seen[cur] + 1
                    queue.append(nxt)
        seen.pop(path)
        return dict(sorted(seen.items(), key=lambda kv: (kv[1], kv[0])))

    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Rank notes for a query: title > tags and aliases > summary > body."""
        qt = tokens(query)
        if not qt:
            return []
        rows = []
        for n in self.notes.values():
            title_t = set(tokens(n.title)) | set(tokens(" ".join(n.aliases)))
            tag_t = set(tokens(" ".join(n.tags)))
            desc_t = set(tokens(n.summary))
            body = Counter(tokens(mask_code(n.body)))
            score = 0.0
            for t in qt:
                score += 4.0 * (t in title_t) + 2.5 * (t in tag_t) + 1.5 * (t in desc_t)
                score += min(body.get(t, 0), 8) * 0.25
            if score <= 0:
                continue
            if all(t in title_t | tag_t | desc_t or body.get(t) for t in qt):
                score *= 1.5            # every term present somewhere
            if n.kind in ("governance", "rule", "note", "skill"):
                score *= 1.15           # the rules outrank the prose that follows them
            score += 0.05 * len(self.backlinks.get(n.path, ()))
            rows.append({"path": n.path, "title": n.title, "project": n.project, "kind": n.kind,
                         "summary": n.summary, "score": round(score, 2)})
        rows.sort(key=lambda r: (-r["score"], r["path"]))
        return rows[:limit]

    # -- the graph (README context/vault/graph.json) ------------------------ #

    def graph(self) -> dict:
        ids = {p: i for i, p in enumerate(sorted(self.notes))}
        edges = sorted({(ids[p], ids[l.target]) for p, n in self.notes.items() for l in n.links
                        if l.target and l.target != p})
        degree = [0] * len(ids)
        for a, b in edges:
            degree[a] += 1
            degree[b] += 1
        unresolved: dict[str, list[str]] = defaultdict(list)
        for p in sorted(self.notes):
            for target in self.unresolved(p):
                unresolved[target].append(p)
        nodes = [{"path": p, "title": n.title, "project": n.project, "kind": n.kind, "tags": n.tags,
                  "aliases": n.aliases, "permalink": n.permalink or "", "summary": n.summary,
                  "words": n.words, "source_url": n.source_url, "degree": degree[ids[p]]}
                 for p, n in sorted(self.notes.items())]
        payload = json.dumps([nodes, [list(e) for e in edges]], sort_keys=True, ensure_ascii=False)
        return {
            "schema_version": GRAPH_SCHEMA_VERSION,
            "fingerprint": sha256(payload)[:16],
            "counts": {"notes": len(nodes), "edges": len(edges),
                       "orphans": sum(1 for d in degree if d == 0), "unresolved": len(unresolved)},
            "nodes": nodes, "edges": [list(e) for e in edges],
            "unresolved": {k: sorted(set(v)) for k, v in sorted(unresolved.items())},
        }

    # -- health --------------------------------------------------------------- #

    def lint(self) -> list[dict]:
        """Findings: unresolved links, note front matter, orphans, repeated titles."""
        out: list[dict] = []
        for n in sorted(self.notes.values(), key=lambda x: x.path):
            for l in n.links:
                if l.target or l.kind in ("external", "asset", "repo-file"):
                    continue
                sev = "info" if l.kind == "site" else "warning"   # a site route a layout may generate
                out.append({"severity": sev, "check": "unresolved-link", "path": n.path, "line": l.line,
                            "message": f"{l.style} link to {l.raw!r} does not resolve to a note"})
            if n.kind == "note":
                fm, _, _ = frontmatter(read_text(self.root / n.path))
                for key, want in (("title", None), ("kind", "note")):
                    if not fm.get(key) or (want and fm.get(key) != want):
                        out.append({"severity": "error", "check": "note-front-matter", "path": n.path, "line": 1,
                                    "message": f"a note needs `{key}:`" + (f" {want}" if want else "")
                                    + " in its front matter (README's note format)"})
        linked = {"toolkit", "service", "case-study", "rule", "skill", "note", "operations", "decision"}
        for n in sorted(self.notes.values(), key=lambda x: x.path):
            if n.kind in linked and not self.backlinks.get(n.path) and not self.outlinks(n.path):
                out.append({"severity": "info", "check": "orphan", "path": n.path, "line": 1,
                            "message": "no links in or out: nothing in the vault leads here"})
        return out

    def repeated_titles(self) -> dict[str, list[str]]:
        groups: dict[str, list[str]] = defaultdict(list)
        for n in self.notes.values():
            groups[norm(n.title)].append(n.path)
        return {self.notes[ps[0]].title: sorted(ps) for k, ps in sorted(groups.items()) if len(ps) > 1}


def build_vault(root: Path = ROOT, cfg: dict | None = None) -> Vault:
    cfg = cfg or load_config()
    return Vault([parse_note(p, k, read_text(root / p)) for p, k in discover(cfg, root)], root)


__all__ = ["GlobSet", "Link", "Note", "Vault", "build_vault", "collected", "discover", "extract_links",
           "glob_regex", "load_config", "mask_code", "parse_note", "tracked_markdown"]
