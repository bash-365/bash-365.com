# ADR 0004 — One staging environment from `develop`, production from `main`, versions by release-please

- **Status**: proposed (accepted when the pull request that adds it is promoted to `main`)
- **Date**: 2026-12-14
- **Deciders**: Amr Abdel-Motaleb (maintainer)
- **Related**: [docs/branching.md](../branching.md), `.github/workflows/azure-swa.yml`, `branch-policy.yml`, `sync-develop.yml`, `release.yml`

## Context

- **Preview slots ran out.** Every pull request deployed its own Azure Static Web Apps environment (`pr<N>`). The app is on the Free plan, which allows three. With more than three pull requests open, every new one failed its `Deploy (skip Oryx)` check with "This Static Web App already has the maximum number of staging environments". On 2026-12-14 that was #103, #110, #111 and #112, a red check unrelated to any of their changes.
- **Slots leaked.** A pull request closed while it conflicted kept its slot (#104's `pr104`), because GitHub runs no `pull_request` workflow for a conflicting pull request, so the close job never ran.
- **Nothing was versioned.** `release.yml` calls release-please on every push to `main`. The organization does not let `GITHUB_TOKEN` open pull requests, and no `RELEASE_PLEASE_TOKEN` is set, so the run succeeds without doing anything: the repository has no tag, no release and a manifest still at `0.1.0`.
- **The changelog rules disagreed.** `AGENTS.md` asked for hand-written `[Unreleased]` entries; the constitution's governance section says never to hand-edit `CHANGELOG.md`.
- **`main` was both integration and production.** Every merge deployed production at once, and the only place to see a change before then was its pull request's preview, which no longer worked.

## Decision

- **Branches.** `develop` is the integration branch and `main` is production; `main` stays the default branch. Work branches are cut from `develop` and merged into it. `develop` reaches `main` through a promotion pull request. A production fix is a `hotfix/*` branch cut from `main` and merged into it. Every merge is a merge commit.
- **Environments.** A push to `develop` deploys one named Static Web Apps environment, `staging`; a push to `main` deploys production; a pull request builds and deploys nothing. Before each staging deploy, `azure-swa.yml` deletes any `pr<N>` environment. Staging gets production's app settings except `CHAT_ISSUES_TOKEN`, and a `robots.txt` that disallows crawling.
- **What may enter `main`.** `branch-policy.yml` passes a pull request into `main` only from `develop`, `hotfix/*`, `release-please--*` or `dependabot/*`, or one that changes nothing but the social lane (`drafts/linkedin/`, `drafts/x/`, `.github/linkedin-log.json`, `.github/x-log.json`). The social lane publishes from `main` on a fixed cadence and never changes the built site.
- **Keeping the branches together.** `sync-develop.yml` merges `main` into `develop` after every push to `main`. That covers hotfixes, release pull requests and the automated publish-log pushes. A conflict opens an issue.
- **Versions.** The site has one SemVer version, cut on `main` only, by release-please from Conventional Commits. release-please owns `CHANGELOG.md`, the manifest and the tags, and nobody edits them by hand. The hand-kept `[Unreleased]` section is the record from before versioning.
- **Traceability.** Every Azure build writes `/version.json` with the last release, the commit, the branch and the build time.
- **Automations follow.** The content loop, gardener, content review, preacher, brain refresh, `/commit-publish` and the agent skills open their pull requests into `develop`.

## Consequences

**Positive**

- One preview slot is used, whatever the number of open pull requests, and leaked slots are reclaimed automatically.
- Changes are seen together on staging, with the chat working, before production.
- Production gets a version, a changelog that follows the commits, and `/version.json` to show which commit and release an environment runs.
- The branch rules are enforced by checks, without branch protection, which `main` does not have.

**Negative**

- A pull request no longer has a preview URL of its own. Reviewers read the build, run the site locally, or look at staging after the merge.
- A broken merge into `develop` breaks staging for everyone until a fix merges: fix forward.
- Promotion is an extra step. Changes reach production only when someone promotes `develop`.
- It needs two of the maintainer's one-time steps before it works fully: a federated credential for `refs/heads/develop` (until then, the staging deploy fails at Azure login) and a `RELEASE_PLEASE_TOKEN` (until then, no version is cut).
- `main` still takes direct automated pushes (the publish logs) and the social lane, so `develop` is a superset of `main` only through the sync.

## Alternatives considered

- **Keep per-PR previews on the Standard plan.**
  - It allows 10 environments, for a monthly fee.
  - It moves the limit rather than removing it, keeps the leak, and still deploys production on every merge.
- **Per-PR previews on demand (a label).**
  - It needs fewer slots, but still more than one, plus a label rule to police.
  - It doesn't give an integration environment.
- **Staging from `main`, production from release tags.**
  - It puts deploys behind release-please, which cannot open its pull request here yet.
  - It changes what `main` means for every fleet tool that treats it as production.
- **Full GitFlow with `release/*` branches.**
  - It is too much ceremony for a one-person practice.
  - release-please already provides the release step.

## Supersedes / Superseded by

- Supersedes: none
- Superseded by: none
