#!/usr/bin/env python3
"""Tests for scripts/sites/sites.py. Offline: `fetch` answers from a dict.

    python3 scripts/sites/test_sites.py
"""
from __future__ import annotations

import contextlib
import gzip
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sites  # noqa: E402

HOME = "https://www.example.com"
SRC = "https://org.github.io/tool/"
SITE = {"name": "tool", "repo": "org/tool", "source": SRC, "path": "/tool/", "title": "Tool", "summary": "A tool."}
OTHER = {"name": "docs", "repo": "org/docs", "source": "https://org.github.io/docs/", "path": "/docs/",
         "title": "Docs", "summary": "Docs."}
CFG = {"org": "org", "home": HOME, "discover": True, "skip": ["org/home"], "sites": [SITE]}
META = gzip.compress(b"pagefind_dcd\x86e1.6.0\x83jen_592197c\x19\x03``\x83jen_65d4c2f\x19\x03")

WEB = {
    SRC: '<html><head><meta charset="utf-8"><title>Tool: home</title><link rel="canonical" href="' + SRC + '">'
         '<link rel="stylesheet" href="a/site.css"><script src="/tool/a/app.js"></script></head><body>'
         '<svg><title>a drawing</title></svg><a href="guide/">Guide</a> <a href="missing.html">x</a>'
         '<a href="https://org.github.io/docs/start">Docs</a> <a href="https://elsewhere.example/">out</a>'
         '<canvas data-sample="one.csv"></canvas><p>Published at ' + SRC + '.</p></body></html>',
    SRC + "guide/": "<html><head><title>Guide | Tool</title><meta name=description content='How to'></head></html>",
    SRC + "sitemap.xml": f"<urlset><url><loc>{SRC}</loc></url><url><loc>{SRC}guide/</loc></url></urlset>",
    SRC + "a/site.css": "@import 'more.css'; body{background:url(../img/bg.png)}",
    SRC + "a/more.css": "", SRC + "img/bg.png": b"\x89PNG",
    SRC + "a/app.js": "fetch(`${B}samples/${id}`); s=`${root}a/search.js`; ids=['two.csv','../../../etc/x.json']",
    SRC + "a/search.js": "", SRC + "samples/one.csv": "1", SRC + "samples/two.csv": "2",
    SRC + "pagefind/pagefind-entry.json": '{"languages":{"en":{"hash":"en_18cd3e6b91","wasm":"en"}}}',
    SRC + "pagefind/pagefind.en_18cd3e6b91.pf_meta": META,
    SRC + "pagefind/fragment/en_592197c.pf_fragment": b"f", SRC + "pagefind/index/en_65d4c2f.pf_index": b"i",
    SRC + "part/": "<html><head><title>Part</title></head></html>",
    SRC + "part/sitemap.xml": "<urlset></urlset>",
}


def web(pages: dict, down: tuple[str, ...] = ()):
    """A stand-in for sites.fetch."""
    def fetch(url, headers=None):
        if any(url.startswith(d) for d in down):
            raise sites.SitesError(f"{url}: down")
        body = pages.get(url)
        if body is None:
            return sites.Response(url, 404, b"")
        return sites.Response(url, 200, body if isinstance(body, bytes) else body.encode())
    return mock.patch.object(sites, "fetch", fetch)


def quiet():
    return contextlib.redirect_stderr(io.StringIO())


class Crawling(unittest.TestCase):
    def test_finds_everything_a_visitor_can_ask_for(self):
        pages = {**WEB, SRC: WEB[SRC].replace("</body>", '<a href="part/">p</a></body>')}
        with web(pages):
            got = sites.crawl({**SITE, "seeds": ["part/sitemap.xml"]})
        want = {("index.html" if u == SRC else u[len(SRC):] + ("index.html" if u.endswith("/") else "")) for u in pages}
        self.assertEqual(want, set(got.files))
        self.assertEqual(["missing.html (linked from index.html)"], got.broken)

    def test_stays_inside_the_site_and_its_folder(self):
        c = sites.Crawl(SITE)
        for url in ("https://elsewhere.example/a", "https://org.github.io/tools/", "../docs/", "mailto:a@b.c", "#x"):
            self.assertIsNone(c.inside(url, SRC), url)
        self.assertEqual("", c.inside(SRC.rstrip("/"), SRC))
        self.assertEqual("a b/", c.inside("a%20b/?q=1#z", SRC))
        for path in ("../x", "a/../../x", "/etc/x", "a\\b", "..", "a//b"):
            self.assertIsNone(sites.Crawl.file_for(path), path)
        self.assertEqual("a/index.html", sites.Crawl.file_for("a/"))

    def test_outline_lists_pages_and_the_sites_inside(self):
        pages = {**WEB, SRC: WEB[SRC].replace("</body>", '<a href="part/">p</a></body>')}
        with web(pages):
            got = sites.crawl({**SITE, "seeds": ["part/sitemap.xml"]})
        listed, parts = sites.outline(got, SITE)
        self.assertEqual([("Tool: home", "/tool/"), ("Guide", "/tool/guide/")], [(p["title"], p["path"]) for p in listed])
        self.assertEqual([("Part", "/tool/part/", 1)], [(p["title"], p["path"], p["page_count"]) for p in parts])


class Rewriting(unittest.TestCase):
    def setUp(self):
        self.rewrite = sites.rewriter([SITE, OTHER], HOME)

    def test_html_addresses_change_and_prose_does_not(self):
        out = self.rewrite("index.html", WEB[SRC].encode()).decode()
        self.assertIn(f'rel="canonical" href="{HOME}/tool/"', out)
        self.assertIn(f'href="{HOME}/docs/start"', out)
        self.assertIn(f"Published at {SRC}.", out)
        self.assertEqual(1, out.count(sites.SLASH_FIX))
        self.assertNotIn(sites.SLASH_FIX, self.rewrite("page.html", b"<head></head>").decode())

    def test_other_files(self):
        self.assertEqual(f"<loc>{HOME}/tool/a</loc>".encode(), self.rewrite("sitemap.xml", f"<loc>{SRC}a</loc>".encode()))
        self.assertEqual(b'"https:\\/\\/www.example.com\\/tool\\/"',
                         self.rewrite("a.json", b'"https:\\/\\/org.github.io\\/tool\\/"'))
        self.assertEqual(b"https://org.github.io/toolbox/", self.rewrite("a.txt", b"https://org.github.io/toolbox/"))
        for name in ("a.js", "a.png"):
            self.assertEqual(SRC.encode(), self.rewrite(name, SRC.encode()))


class Planning(unittest.TestCase):
    def repo(self, name, **more):
        return {"name": name, "full_name": f"org/{name}", "has_pages": True, "archived": False, "private": False,
                "html_url": f"https://github.com/org/{name}", "description": f"{name}.", **more}

    def test_new_sites_are_found_by_themselves(self):
        repos = [self.repo("tool"), self.repo("home"), self.repo("fresh"), self.repo("Odd"),
                 self.repo("plain", has_pages=False), self.repo("old", archived=True)]
        found, notes = sites.plan_sites(CFG, repos)
        self.assertEqual(["tool", "fresh"], [s["name"] for s in found])
        self.assertEqual("https://org.github.io/fresh/", found[1]["source"])
        self.assertEqual(2, len(notes))
        self.assertEqual(["tool"], [s["name"] for s in sites.plan_sites({**CFG, "discover": False}, repos)[0]])

    def test_private_repositories_never_appear(self):
        body = json.dumps([self.repo("tool"), self.repo("secret", private=True)])
        with web({"https://api.github.com/orgs/org/repos?type=public&per_page=100&page=1": body}):
            self.assertEqual(["tool"], [r["name"] for r in sites.list_repos("org")])

    def test_config_mistakes_are_named(self):
        self.assertEqual([], sites.config_errors(CFG))
        bad = {**CFG, "sites": [SITE, {**SITE, "name": "b", "title": ""}, {**OTHER, "path": "/elsewhere/"}]}
        text = "\n".join(sites.config_errors(bad))
        for part in ("b: `title` is required", "already used by tool", "must equal the path of `source`"):
            self.assertIn(part, text)


class Mirroring(unittest.TestCase):
    API = "https://api.github.com/orgs/org/repos?type=public&per_page=100&page=1"

    def run_mirror(self, pages, out, down=(), previous=None):
        pages = {self.API: "[]", **pages}
        with web(pages, down), quiet(), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(sites, "read_yaml", lambda *a: previous or {}):
            return sites.mirror(CFG, out)

    def test_a_source_that_is_down_keeps_the_copy_www_has(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp, "one")
            data = self.run_mirror(WEB, first)
            self.assertTrue(data["sites"][0]["copied"])
            self.assertEqual("/tool/sitemap.xml", data["sites"][0]["sitemap"])
            live = {f"{HOME}/{sites.MANIFEST}": (first / sites.MANIFEST).read_bytes()}
            for file in (first / "tool").rglob("*"):
                if file.is_file():
                    url = f"{HOME}/tool/{file.relative_to(first / 'tool').as_posix()}"
                    live[url[: -len("index.html")] if url.endswith("/index.html") else url] = file.read_bytes()
            second = Path(tmp, "two")
            again = self.run_mirror(live, second, down=(SRC,), previous=data)
            self.assertEqual(data["pages"], again["pages"])
            self.assertEqual((first / sites.MANIFEST).read_text(), (second / sites.MANIFEST).read_text())
            with web(live):
                self.assertFalse(sites.changed(CFG, second))

            live[f"{HOME}/tool/samples/one.csv"] = b"tampered"
            third = self.run_mirror(live, Path(tmp, "three"), down=(SRC,), previous=data)
            self.assertFalse(third["sites"][0]["copied"])
            self.assertEqual([], third["pages"])

    def test_a_site_over_the_budget_is_linked_not_copied(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(sites, "MAX_BYTES", 5000):
            pages = {**WEB, SRC + "img/bg.png": b"x" * 4500}
            data = self.run_mirror(pages, Path(tmp, "out"))
            self.assertFalse(data["sites"][0]["copied"])
            self.assertFalse(Path(tmp, "out", "tool").exists())

    def test_first_deploy_counts_as_changed(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.run_mirror(WEB, Path(tmp, "out"))
            with web({}):
                self.assertTrue(sites.changed(CFG, Path(tmp, "out")))

    def test_refuses_a_folder_with_something_in_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "x").write_text("x")
            with self.assertRaises(sites.SitesError):
                self.run_mirror(WEB, Path(tmp))


if __name__ == "__main__":
    unittest.main()
