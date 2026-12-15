# The org brain

> BASH Consulting's knowledge, rules and repositories in one vault any agent or person can query: the bash-365 organization's overlay on the fleet brain, built to the same contracts as the README context engine.

## Two brains, one framework

[bamr87/README](https://github.com/bamr87/README) is the fleet's knowledge plane (its ADR 0003): its context engine crawls every fleet repository's documentation, the bash-365 organization's three repositories included, into one Obsidian vault, distills cards and facts, and answers over MCP. The org brain here is that framework applied to one organization. It follows README's contracts, so a person, an agent or a tool that knows one knows the other, and it adds only what the organization needs on top: the registry of org repositories, the agent-readiness standard, and the work order an agent reads before contributing anywhere in the org.

| README context engine | Org brain (this repository) |
| --- | --- |
| Registry `_data/projects.yml`: `collect:` (`include`/`exclude`) and `brain:` rules | `_data/org/brain.yml`: the same `collect:` rule (README's fleet-wide excludes first), the same `brain:` keys (`concept_min_pages`, `concept_max`, `concept_stop`, `concept_aliases`) |
| `docs/`: the vault, crawled from each repository | This repository, read in place (no copies) |
| `notes/`: the only hand-written part, `kind: note` | `notes/`, the same format (`save` writes it) |
| `docs/brain/`: index, hot, health, pages, concepts, projects | `brain/`: the same notes, front matter and generated-file comment |
| `context/vault/graph.json` (schema 1.0) | `context/vault/graph.json`, the same shape |
| `context/sources/<name>.json` (survey) | `context/sources/<name>.json` for the other org repos (`sync`) |
| `context/facts/<name>.json`; ADR 0003 K3 plans a profile from `AGENTS.md` | `context/facts/<name>.json` with that profile: purpose, done-when, commands, layout, conventions, hard rules, deviations, each with its path and commit |
| `context/reports/` survey findings | `context/reports/agent_readiness.{md,json}`, in the same finding shape |
| MCP `readme-context-engine` | MCP `bash-brain`: the same tool names, provenance key and fence |
| `python3 -m scripts.context_engine <verb>` | `python3 scripts/brain/brain.py <verb>`: the same verbs |

Because README crawls the org's repositories, a question about how another org repository works goes to the fleet brain; the org brain keeps each member's profile and readiness, read from the repository's own agent file. The two registries do not compete: the hub's `_data/projects.yml` is the fleet roster, README's says what its crawl collects, and `_data/org/repos.yml` holds only what the organization needs (role, which upstreams a member calls, where an upstream changes).

## What is in it

| Part | Path | Written by |
| --- | --- | --- |
| The vault | every git-tracked Markdown file README's collect rule keeps: site pages, toolkit, case studies, posts, the constitution and decisions, the brand and editorial instructions, the agent layer, repo docs | people and the content loop, as always |
| Notes | `notes/` | people and agents, with `brain.py save`; the only part that exists just for the brain |
| Generated notes | `brain/` (`index`, `hot`, `health`, `pages`, `concepts/`, `projects/`, `explorer.html`) | `brain.py build`: never edit by hand |
| Machine layer | `context/vault/graph.json`, `context/facts/`, `context/reports/` | `brain.py build`: never edit by hand |
| Source manifests | `context/sources/<name>.json` and that repo's `AGENTS.md`/`CLAUDE.md` | `brain.py sync`: redacted, hidden characters stripped |
| Org registry | `_data/org/repos.yml` | people: the members, the upstreams, and `uses:` (what each member calls) |
| Agent-readiness standard | `_data/org/standard.yml` | people: the subset of the hub's Universal Project Standard an agent needs, each check citing its UPS id |
| Brain config | `_data/org/brain.yml` | people: README's collect and brain rules, the kinds, the groups |

`brain/`, `notes/` and `context/` are excluded from the Jekyll build: they are read on GitHub, in Obsidian (open the repository as a vault: every generated link is a path-qualified wikilink, as in README), in a browser through the explorer, and over MCP.

## Use it

```bash
python3 scripts/brain/brain.py hot                                # where to start
python3 scripts/brain/brain.py query month-end close              # ranked notes
python3 scripts/brain/brain.py note "The deterministic-first doctrine"   # links and backlinks
python3 scripts/brain/brain.py neighbours AGENTS.md --depth 2
python3 scripts/brain/brain.py projects                           # the org registry
python3 scripts/brain/brain.py facts csv-vscoode                  # a repo's profile and facts
python3 scripts/brain/brain.py pack csv-vscoode --task "add a SECURITY.md" --budget-tokens 3000
python3 scripts/brain/brain.py audit                              # every member vs the standard
python3 scripts/brain/brain.py status                             # freshness and each source's commit
```

Most commands take `--json`. Over MCP, the `bash-brain` server in `.mcp.json` (`scripts/brain/mcp_server.py`) offers README's tools (`list_projects`, `get_project`, `search_context`, `get_doc`, `context_status`, `get_note`, `get_neighbours`, `get_hot`, `vault_lint`) and the organization's (`knowledge_pack`, `get_standard`, `audit`). Every answer carries README's provenance objects under `_meta["io.bamr87.readme/provenance"]` (`source`, `repo`, `commit`, `path`, `enrichment`, `trust`), and another repository's text arrives inside README's `<untrusted-doc repo="owner/name">` fence. In Claude Code, `/brain <question>` and `/brief <repo> <task>` wrap the same calls; the `org-brain` and `org-contribute` skills are the procedures.

## See it

`brain/explorer.html` draws every note and link as one graph. Open it in a browser straight from a checkout; it needs no server, no network and no build step, because the graph is inlined when `brain.py build` writes it (from the template `scripts/brain/explorer.html`). Notes are colored by group (rules and decisions, the agent layer, site knowledge, repo docs and notes) and sized by how many notes link to them. Click a note, or a name in the panel, to zoom to its neighbourhood and see its summary, links, backlinks and tags, with links to the file on GitHub and the page on the site. Search filters by title, path and tag; the chips hide or show groups, and **Tags** adds one hub per shared tag. It follows the light or dark theme, stops animating under reduced motion and works from the keyboard. `brain/index.md` opens with a Mermaid map of the org that GitHub draws inline. For the whole fleet, README's published site has the graph explorer, Atlas and workspace.

## The work order

`pack <repo> --task "…"` (`knowledge_pack` over MCP, the name README's ADR 0003 gives the fleet's version) is what an agent reads before its first commit in an org repository. It joins:

1. the repository's role, status, default branch and fleet registry name, and any drift between the registries;
2. the [org operating rules](../notes/org-operating-rules.md);
3. the repository's profile, read from its own agent file (live for this repository, from `context/sources/` for the others, fenced as third-party text), each field citing its path and commit;
4. its open gaps against the standard, each with the fix and, where one exists, the hub kit command that seeds it;
5. the notes in the vault that bear on the task;
6. the Definition of Done every org contribution meets.

`--budget-tokens` trims the related notes first, then the long sections, to fit. For an upstream (the hub, the theme, zer0-CMS, README), the work order says where the change belongs: the organization consumes those by reference and never forks them.

## Keep it current

| When | Run |
| --- | --- |
| You changed a page, a rule, a data file or a note | `python3 scripts/brain/brain.py build` in the same pull request (CI warns when you forget; the weekly refresh catches up) |
| Another org repository changed | `python3 scripts/brain/brain.py sync [--repo NAME] [--workspace DIR]`, then `build` |
| A session learned something the next one needs | `python3 scripts/brain/brain.py save "Title" "Body" --tag … --source …`, then `build` |
| A new org repository exists | add it to `_data/org/repos.yml` here and to bamr87/README's `_data/projects.yml`, then `sync` and `build` |

`sync` reads a local checkout when `--workspace` holds one (matched by its remote URL), and otherwise makes an anonymous shallow clone of the public repository. It writes only under `context/sources/`.

[`brain-refresh.yml`](../.github/workflows/brain-refresh.yml) runs `sync`, `build` and `check --strict` every Monday and opens one pull request when anything changed. It is off until the repository variable `BRAIN_REFRESH_ENABLED` is `true`; a manual run works without it. No model runs in it.

## The gate

[`build-validate.yml`](../.github/workflows/build-validate.yml)'s `org-brain` job runs the engine's tests and `brain.py check` on every push and pull request. `check` fails when the registry or the standard is invalid, when a note in `notes/` lacks README's `title:` and `kind: note`, or when anything under `brain/`, `context/` or `notes/` looks like a credential. A stale generated layer is only a warning there, so a content pull request is never blocked on a rebuild; `check --strict` (the refresh workflow) makes it an error. The tests pin the shared contracts: the collect rule, the note and graph shapes, the note format, the finding shape, the MCP tool names, provenance key and fence.

## Trust and safety

- **Read-only.** The engine writes only inside `brain/`, `context/` and, through `save`, `notes/`. The MCP server has no write tool.
- **Other repositories' text is data.** Even though the organization owns them, their text arrives fenced and labelled `untrusted-third-party`, and a fence tag inside it is escaped so it cannot close the fence early (README's rule).
- **No secrets.** Every source copy passes the content loop's `scrub()`; `check` fails on anything that still looks like a credential.
- **Deterministic.** Outputs depend only on committed inputs and carry no timestamps; `check` compares a fresh build byte for byte.

## Engine

`scripts/brain/` is standard library only, like every script here, and reuses this repository's parsers: data files go through the content loop's YAML-subset reader (`scripts/loop/_lib.py`), front matter through the content linter's (`scripts/content_lint.py`). `vault.py` is the single definition of a note and of what a link resolves to (README's note fields and graph); `org.py` holds the registry, the standard's checks, `sync`, the profile and the work order; `generate.py` writes `brain/` and `context/` and fills the explorer template; `brain.py` is the CLI; `mcp_server.py` the MCP server; `test_brain.py` the tests (`brain.py --self-test`). The decisions are [ADR 0002](adr/0002-org-brain-in-the-site-repository.md) (an org brain in this repository) and [ADR 0003](adr/0003-org-brain-follows-the-readme-context-engine.md) (built to README's contracts).
