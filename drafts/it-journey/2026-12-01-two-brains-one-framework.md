---
title: "Two brains, one framework"
description: "A second brain built for one organization meets the fleet's knowledge plane: registering the org upstream, adopting the plane's contracts, and keeping only what is the org's own."
date: 2026-12-01
categories: [it-journey]
tags: [claude-code, mcp, second-brain, knowledge-management, obsidian, architecture, governance, ai-workflows, agents, bash-365]
draft: true
---

## The ask

A week after a second brain shipped in bash-365.com, the owner asked for one sentence's worth of change: "this whole framework and functionality should be aligned with the README repo." README is the fleet's own context engine: it crawls every repository's documentation into an Obsidian vault, distills cards and facts, draws a graph, and answers over MCP. The org brain had been built beside it, not on it.

## What "aligned" turned out to mean

Reading README before touching anything answered the question better than any guess. Its ADR 0003, written a week earlier, makes README the fleet's knowledge plane: one crawl, one link resolver, one provenance model, one set of MCP tools, "so none of them can disagree". It even named `bash-365.com` among the repositories it did not yet cover, and listed the alternative it rejected: "a second collect, a second set of screens and a second provenance model, so two answers to every question." The org brain was exactly that alternative.

So the work split in two, one pull request in each repository that owns its half:

1. **README learns about the org.** Three rows in its registry, a stale owner fixed in its survey inventory (`bamr87/csv-vscoode` had moved to `bash-365`), one test widened from "every repo belongs to bamr87" to the fleet's actual owners, and the engine's own `collect` and `build`. No hand-edited corpus, no AI calls: every existing card was already heuristic, so a keyless build changed nothing it should not.
2. **The org brain adopts README's contracts.** Not its code: the engine is 6,700 lines tied to a crawl and a MkDocs site, and bash-365's scripts are standard library only. Instead, every shape a person, agent or tool touches became README's: the `notes/`, `brain/`, `context/` layout; the collect rule and its default excludes; note front matter and the generated-file comment; path wikilinks; the graph file and schema; the finding shape; the CLI verbs; the MCP tool names, the provenance key and the untrusted-text fence.

## The useful trick: implement the plan, not just the present

README's ADR describes tools it has not built yet: a `knowledge_pack` tool for a token-budgeted work order, and per-repository profiles read from each repo's own `AGENTS.md` (purpose, done-when, commands, layout, conventions, hard rules, deviations, each citing its path and commit). The org brain already had both ideas under other names (a "brief" and a "card"). Renaming them to the planned names and fields means that when README ships them, the org's version is already the same shape, and three real repositories have exercised it.

## What the re-sync showed

Pulling the other two org repositories again showed they had moved since the first build: the apex redirect now passed every agent-readiness check, and the CSV extension had gained an `AGENTS.md`. It also showed a quiet bug: the extension's registry row still named `CLAUDE.md` as its agent file, which was now a two-line pointer, so its profile came back empty. The fix was a rule the fleet already has (decision D4): `AGENTS.md` is canonical whenever it exists.

## Pinning a contract you do not own

Two implementations of one contract will drift unless something notices. The org brain's tests now pin README's shapes directly: the graph node's exact field set, the provenance object's six keys, the fence's attribute, the generated note's front matter, the note format `save` writes, the MCP tool names. When README changes one, a red test here says so, instead of an agent finding out from a confusing answer.

## Working with AI: tips from this session

- **Read the other side's decision records before aligning.** The ADR said what alignment meant, named the gap, and listed the rejected design. It turned "align" from a judgement call into a checklist.
- **Change each repository in its own pull request, upstream first.** The registry change went to README; the contract change stayed in bash-365. Neither repository was edited from the other.
- **Run the owner's engine, not a lookalike.** README's corpus came from `collect` and `build`, the same commands its scheduled workflow runs, so the diff is exactly what the next scheduled run would have produced.
- **Check whether "safe to run" is true before running.** A keyless build would have downgraded AI-written cards to heuristic ones; the manifest showed every card was already heuristic, so it was safe.
- **Implement the planned interface when one exists.** Matching names and fields the other repository has committed to in a decision record costs nothing now and saves a migration later.
- **Let a test hold the contract.** Shared shapes belong in assertions, not in a paragraph someone has to remember.
