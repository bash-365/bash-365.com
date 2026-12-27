# ADR 0004 — Copy the org's public sites into www at deploy

- **Status**: proposed
- **Date**: 2026-12-27
- **Deciders**: proposed by Claude Code at the maintainer's request; accepted when the maintainer merges the pull request
- **Related**: [docs/org-sites.md](../org-sites.md), feature B365-015

## Context

The organization has 11 public repositories. Four publish a site: arch, bashos and label-studio under `bash-365.github.io`, csv-vscoode under `apps.bash-365.com`. The maintainer asked for all of it on www.bash-365.com, kept current without hand work, with one page that lists every site. www is an Azure Static Web App on the Free plan, which serves files and cannot proxy to another host. The four sites use three build tools (Astro, MkDocs, archstudio).

Number 0003 is left to the open pull request #115.

## Decision

The deploy workflow copies each site **as published**, by crawling it, into a folder with the same path on www. Addresses of copied sites are rewritten to www in links, canonical tags, sitemaps and agent files; prose is left alone. Nothing copied is committed. A public org repository that switches on GitHub Pages is copied without a change here.

This publishes `/arch/bash-365-com/`, arch's own site about this repository, which shows its internal documents and drafts as pages. PRD FR2 keeps those files out of the Jekyll build. They are public on GitHub and on `bash-365.github.io` already; whether they belong on this domain is the maintainer's call in the review of this change. The other choice is to leave that part out.

## Consequences

**Positive**

- One address, one directory, one search for everything the organization publishes.
- No change and no token in the four repositories, and no build tool of theirs here.
- A source that is down does not remove a section: the copy on www is used again.

**Negative**

- Up to six hours pass before www shows a change in another repository, unless someone runs the workflow.
- The same pages answer at two addresses until each repository names www as its canonical address.
- About 55 MB of the 250 MB that the Free plan allows is used by the copies, in each preview too.
- Scripts of the copied sites run on the www origin. They are the organization's own code from its own default branches.
- A file that no page, script or sitemap names is not copied. When this was written those were source maps, spare icons and unused language files.

## Alternatives considered

- **Build each site from source here** — four builds in three toolchains in front of every deploy of the marketing site, running other repositories' build scripts in this workflow.
- **Have each repository push its build here** — immediate, but it needs a write token to this repository in four others.
- **Download the GitHub Pages artifact** — exact, but GitHub keeps it for one day.
- **Subdomains or redirects** — no copy to keep, but the content stays off www, which is what was asked for.
- **A proxy in front of www (Azure Front Door)** — always current, at a monthly cost and one more thing to run.

## Supersedes / Superseded by

- Supersedes: none
- Superseded by: none
