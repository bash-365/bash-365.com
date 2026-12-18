<!-- Workspace-specific instructions for GitHub Copilot.
     See https://code.visualstudio.com/docs/copilot/copilot-customization -->

# BASH Consultants — Copilot Instructions

## Repository Overview

Dual-purpose repository:

1. **Jekyll site** (root) — Marketing & content site for bash-365.com (Denver IT consulting). Uses the `jekyll-theme-zer0` remote theme. Production is the Azure Static Web App at `https://www.bash-365.com`; the bare `bash-365.com` redirects there through `bash-365/bash-365-apex` on GitHub Pages, because Microsoft 365 DNS has no ALIAS records.
2. **VS Code extension** (`extension/`) — "Prompt Orchestrator" — runs AI workflows from `.github/prompts/`. TypeScript, bundled with esbuild.

Treat each sub-project independently; do not mix Jekyll and extension concerns in a single commit.

The repository is also the org brain (`brain/`, `scripts/brain/`, [`docs/brain.md`](../docs/brain.md)): before changing this or any other BASH repository, run `python3 scripts/brain/brain.py brief <repo> --task "…"` and cite the notes you used.

## Tech Stack

| Sub-project | Stack |
|---|---|
| Jekyll site | Ruby 3.x, Jekyll, `jekyll-theme-zer0` (remote theme), Bootstrap 5, Docker-first dev (`docker-compose up`) |
| Extension | TypeScript, VS Code Extension API, esbuild, ESLint |

## Project Structure

```
bash-365.com/
├── _config.yml, _config_dev.yml, _config.azure.yml   # Jekyll configs (dev overrides + Azure)
├── Gemfile, Gemfile.azure                            # Ruby deps
├── docker-compose.yml, Dockerfile                    # Local Jekyll dev
├── _data/, _includes/, _layouts/, _plugins/          # Jekyll theme overrides
├── pages/
│   ├── _posts/           # Blog posts, by section: corp / erp / muses / tech
│   ├── _services/        # Service offerings
│   ├── _toolkit/         # Two-track toolkit docs (business / partners)
│   ├── _case-studies/, _about/
├── assets/               # Static assets
├── scripts/              # Automation
├── extension/            # VS Code "Prompt Orchestrator" extension (self-contained)
└── .github/
    ├── FRONTMATTER.md            # Canonical .prompt.md / .instructions.md schema
    ├── copilot-instructions.md   # This file
    ├── prompts/                  # Reusable agent prompts (.prompt.md)
    └── workflows/                # GitHub Actions
```

## Essential Commands

```bash
# Jekyll site
docker-compose up                              # Start dev server (recommended)
docker-compose exec jekyll bundle exec jekyll build --config '_config.yml,_config_dev.yml'
docker-compose down

# Extension
cd extension && npm install && npm run compile
cd extension && npm run lint
cd extension && npm run watch                  # esbuild watch mode
```

## Frontmatter Standards

All `.prompt.md` and `.instructions.md` files under `.github/` must follow the canonical schema in `.github/FRONTMATTER.md`:

- `.prompt.md` → `mode: agent` + `description` + `date` + `lastmod`
- `.instructions.md` → `applyTo` + `description` + `date` + `lastmod`

Jekyll content under `pages/` follows standard Jekyll frontmatter: `title`, `description`, `date`, `categories`, `tags`, `layout`.

## Workflow Conventions

- **Pull requests into `develop`, never direct pushes**: branch off `develop` (`feature/` `fix/` `docs/` `refactor/` `test/` `chore/`), open a pull request into `develop`, wait for CI (`ci.yml`, `build-validate.yml`, the Azure stack build) to go green, and merge with a **merge commit** — never squash or rebase, never `--admin`, never force-push. A merge into `develop` deploys the one staging environment; promoting `develop` to `main` deploys production. Only `develop`, `hotfix/*`, the release PR, Dependabot and the LinkedIn/X lane may target `main` (`branch-policy.yml`). See `docs/branching.md` (ADR 0004).
- **Conventional commits**: `<type>(<scope>): <subject>` where type ∈ `feat fix docs refactor chore ci` and scope ∈ `posts pages services config extension prompts docs`.
- **Versions and CHANGELOG**: release-please cuts SemVer versions from the Conventional Commits on `main` and writes `CHANGELOG.md`; never edit it or push a tag by hand.
- **Never commit**: `_site/`, `node_modules/`, `vendor/`, `Gemfile.lock` if `.gitignore`'d.

## Editorial Voice (for content under `pages/`)

- Audience: SMB owners and operators evaluating IT consulting.
- Tone: a practitioner talking to a peer — plain language, the number or risk first, finance and systems ideas translated in the same sentence; avoid jargon without definition.
- Always tie technical content back to business outcomes, and treat finance and accounting readers as builders, not as non-technical users.
- **Identity is governed by a single source of truth:** `.github/instructions/brand.instructions.md` (name, mission, voice, doctrine, colors, logo). Read it before brand or positioning work.

## Hard Rules

- Don't restructure the Jekyll theme — it's a remote theme; override via `_includes/`, `_layouts/`, `_sass/` locally.
- Don't bump theme version in `Gemfile` without testing the build.
- Don't refactor `extension/` source unless explicitly asked.
- Don't generate or guess external URLs.

---

**Related:** `AGENTS.md` (cross-tool entry point) · `CLAUDE.md` (Claude Code entry point) · `.github/instructions/brand.instructions.md` (brand SSOT) · `.github/FRONTMATTER.md` · `.github/prompts/commit-publish.prompt.md` · `.github/instructions/` (file-scoped rules) · `.claude/README.md` (Claude-native layer)
