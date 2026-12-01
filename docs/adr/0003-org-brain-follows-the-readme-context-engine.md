# ADR 0003 — The org brain follows the README context engine's contracts

- **Status**: proposed
- **Date**: 2026-12-01
- **Deciders**: requested by the maintainer ("this whole framework and functionality should be aligned with the README repo"); proposed by Claude Code; accepted when the maintainer merges the pull request
- **Related**: [ADR 0002](0002-org-brain-in-the-site-repository.md), [docs/brain.md](../brain.md), bamr87/README ADR 0003 (README as the fleet's knowledge plane) and bamr87/README#100 (the bash-365 organization in its registry)

## Context

ADR 0002 built the org brain in this repository with its own layout (`brain/generated/`, `brain/notes/`, `brain/sources/`), its own graph format, its own MCP tool names and its own fence, and it rejected using the README context engine because that engine is built around the fleet registry and a MkDocs site. Meanwhile bamr87/README's ADR 0003 made README the fleet's knowledge plane, with one crawl, one link resolver, one provenance model and one set of MCP tools, and it named `bash-365.com` among the hub projects it did not yet cover. Two engines answering the same kind of question in different shapes is the failure that ADR warns about ("two answers to every question"), and the maintainer asked for this framework to be aligned with README.

## Decision

1. **README covers the organization.** The org's three repositories are registered in README's `_data/projects.yml` (and its survey inventory), so the fleet brain crawls their documentation; questions about another org repository go there. The org brain no longer copies other repositories' documents.
2. **The org brain is built to README's contracts.** The layout (`notes/` hand-written, `brain/` generated notes, `context/` machine layer), the collect rule and its default excludes, the `brain:` concept keys, the note formats (front matter, generated-file comment, path-qualified wikilinks), the graph (`context/vault/graph.json`, schema 1.0), the source manifest (`context/sources/<name>.json`), the finding shape, the CLI verbs, and the MCP tool names, provenance key and fence are README's.
3. **It keeps only what the organization needs.** The org registry (`_data/org/repos.yml`), the agent-readiness standard and its audit, and the work order. The work order is named `pack` / `knowledge_pack` and each repository's profile follows the fields README's ADR 0003 plans for its K3 profiles (purpose, done-when, commands, layout, conventions, hard rules, deviations, each citing its path and commit), so the org brain serves those shapes before README ships them.
4. **The engine stays here and stays standard library only.** It is about 2,350 lines against README's 6,700, reads this repository live without a crawl, and needs nothing installed, which the content loop and CI rely on. The contracts, not the code, are what is shared; the tests pin them.

## Consequences

**Positive**

- One vocabulary across the fleet: an agent that has used README's MCP server or CLI already knows the org brain's, and the same graph, note and finding shapes can be read by either side's tools.
- Other org repositories' documentation has one home (README's corpus), not two partial copies.
- The org brain exercises README's planned profile and pack shapes early, on three real repositories.

**Negative**

- Two implementations of the same contracts can drift. The org brain's tests pin README's shapes, but a change in README needs a matching change here, by hand.
- The layout moved (`brain/generated/` to `brain/`, `brain/notes/` to `notes/`, `brain/graph.json` to `context/vault/graph.json`, `brain/sources/` to `context/sources/`), and the MCP tool names changed (`search` to `search_context`, `list_repos` to `list_projects`, `get_repo` to `get_project`, `get_brief` to `knowledge_pack`, `brain_status` to `context_status`).
- Generated notes link with wikilinks, which GitHub shows as text; Obsidian, the explorer and README's site read them.

## Alternatives considered

- **Run README's engine on this repository** — its configuration fixes the root to README's own checkout, it needs PyYAML, requests and nltk where this repository's scripts are standard library only, and its collect stage copies pages that this repository already has in place.
- **Retire the org brain and use README alone** — loses the org registry, the agent-readiness standard, the work order and a live view of this repository between README's weekly crawls.
- **Keep the org brain's own contracts** — what the maintainer asked to change.

## Supersedes / Superseded by

- Supersedes: ADR 0002 in part (its layout and the "README's engine is not reused" alternative); its decision to build the org brain in this repository stands.
- Superseded by: none
