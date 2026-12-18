# Branching, environments and versions

How a change travels from a branch to www.bash-365.com, which cloud environment it passes through on the way, and how versions are cut. The decision behind it is [ADR 0004](adr/0004-develop-staging-and-release-versioning.md). This is an internal operations doc: `docs/` is excluded from the Jekyll build.

The model in one line: **work merges into `develop`, which is staging; `develop` is promoted into `main`, which is production; release-please versions `main`.**

## Branches

| Branch | What it is | Pull requests come from | A merge deploys |
| --- | --- | --- | --- |
| `main` | Production, and the default branch (scheduled workflows run from it) | `develop` (a promotion), `hotfix/*`, the release-please release PR, Dependabot, and the social lane | Production: www.bash-365.com |
| `develop` | Integration: what production gets next | Every work branch | Staging: the one Azure staging environment |
| `feature/` `fix/` `docs/` `refactor/` `test/` `chore/`, `loop/*` and the other automation branches | One change each, cut from `develop` | — | Nothing: pull requests build and lint only |
| `hotfix/*` | A production fix, cut from `main` | — | Production, then `develop` through the sync |

Every merge is a merge commit: never squash, rebase, `--admin` or force-push. Nobody pushes to `develop` or `main` directly; the only direct pushes are the sanctioned automated ones (the LinkedIn and X publish logs on `main`) and `sync-develop.yml`.

## The flow

1. **Branch from `develop`:** `git fetch origin && git switch -c feature/<slug> origin/develop`.
2. **Open the pull request into `develop`:** `gh pr create --fill --base develop`. CI builds the GitHub Pages and Azure stacks, lints the content and checks the brain, conformance and verify gates. No cloud environment is created for a pull request.
3. **Merge it.** `azure-swa.yml` deploys `develop` to the staging environment; the run's summary prints the URL, and `<url>/version.json` shows the commit it runs.
4. **Check staging.**
5. **Promote:** open a pull request from `develop` into `main`, titled `chore(config): promote develop to main`, and merge it with a merge commit. That deploys production. Promote small and often: whenever what is on staging is good.
6. **Sync:** `sync-develop.yml` merges `main` back into `develop` after every push to `main`, so the two never drift apart.

**Hotfix:** for a production break or a time-critical correction only. `git switch -c hotfix/<slug> origin/main`, a pull request into `main`, merge; production deploys and the sync carries the fix into `develop`.

**Social lane:** LinkedIn and X drafts (`drafts/linkedin/`, `drafts/x/`) and their publish logs (`.github/linkedin-log.json`, `.github/x-log.json`) go to `main` directly, because they publish from `main` on their own cadence and never change the built site. A draft that links an article must wait until the article has been promoted.

**Automations:** the content loop, the gardener, the content review, the preacher and the brain refresh open their pull requests into `develop`. The LinkedIn draft, weekly and revisit lanes open theirs into `main` (the social lane). Dependabot targets `main`.

`branch-policy.yml` runs on every pull request and fails one into `main` that is none of the above, with the command that retargets it (`gh pr edit <n> --base develop`). Neither branch is protected, so this check is how the policy is kept.

## Environments

| Environment | Source | Where | App settings |
| --- | --- | --- | --- |
| Pull request | The pull request's head | Nowhere: the built site is the `azure-site` artifact, kept 3 days | — |
| Staging | `develop` | The SWA's `staging` environment; each deploy prints its URL | Production's, except `CHAT_ISSUES_TOKEN`, so the chat works but files no real issues |
| Production | `main` | www.bash-365.com | All |

- **Exactly one staging environment.** The Static Web App is on the Free plan, which allows three preview environments. The per-PR environments (`pr<N>`) used before ADR 0004 ran out of them, and a pull request closed while it conflicted never released its slot, because GitHub runs no `pull_request` workflow for a conflicting pull request. The staging deploy now deletes every `pr<N>` environment before it deploys.
- **Staging stays out of search.** On `develop` the build replaces `robots.txt` with `Disallow: /`, and every page keeps production's canonical URL.
- **What runs where.** Every Azure build writes `/version.json`: the last release (`release`), the exact `commit`, the branch (`ref`) and `built_at`.

## Versions

- **One version for the site, SemVer (`vMAJOR.MINOR.PATCH`), cut on `main` only, by release-please** (`release.yml`, which calls the hub's reusable `release-please.yml`; config in `release-please-config.json`, current version in `.release-please-manifest.json`).
- **The commits decide the bump.** A `fix` bumps the patch number, a `feat` the minor number, and a breaking change (`!` after the type, or a `BREAKING CHANGE:` footer) the major number, which is the minor number while the site is below 1.0. `docs`, `chore`, `ci`, `test`, `style` and `build` commits are hidden from the changelog. So the commit subject is the changelog entry: write it for a reader.
- **How a release happens.** release-please keeps one release pull request open against `main`, listing what has reached `main` since the last tag. Merging it bumps the manifest, writes the `CHANGELOG.md` section, tags `vX.Y.Z` and creates the GitHub release. That merge is a push to `main`: production redeploys with the new `release` in `/version.json`, and the sync carries the bump into `develop`.
- **When to release.** After a promotion has been checked in production, so a version always names something production has run.
- **Never** edit `CHANGELOG.md` or the manifest by hand, push a tag, or release from `develop`. The hand-kept `[Unreleased]` section at the top of `CHANGELOG.md` is the record from before versioning; release-please writes its sections above it.

## One-time setup

These are the maintainer's steps: each one changes Azure, a secret or a setting.

1. **Let `develop` sign in to Azure.** The Entra app `sp-bash365-swa-github` needs a federated credential for `refs/heads/develop`. This repository uses immutable OIDC subjects ([automation.md](automation.md)), so:

   ```bash
   az login
   APP_ID="$(az ad app list --display-name sp-bash365-swa-github --query '[0].appId' -o tsv)"
   az ad app federated-credential create --id "$APP_ID" --parameters '{
     "name": "bash-365-develop",
     "issuer": "https://token.actions.githubusercontent.com",
     "subject": "repo:bash-365@337864329/bash-365.com@504711227:ref:refs/heads/develop",
     "description": "GitHub Actions OIDC for bash-365/bash-365.com (develop → staging)",
     "audiences": ["api://AzureADTokenExchange"]
   }'
   ```

   `infra/azure/bootstrap.sh` creates the same credential, but it also re-applies the Bicep template, whose app settings replace production's until the next production deploy. Use the command above on the existing app.
2. **Let release-please open its pull request.** This organization does not allow `GITHUB_TOKEN` to create pull requests, and the repository has no `RELEASE_PLEASE_TOKEN`, so `release.yml` succeeds without doing anything and no version has ever been cut. Add a `RELEASE_PLEASE_TOKEN` secret: a fine-grained token with Contents and Pull requests read and write on this repository, or an organization secret shared with the repositories that use release-please. A pull request opened with it also runs CI, which one opened with `GITHUB_TOKEN` would not.
3. **Keep `main` as the default branch.** Scheduled workflows run from the default branch, and the social lane publishes from `main`. Open pull requests with `--base develop`; `branch-policy.yml` catches a wrong base.
