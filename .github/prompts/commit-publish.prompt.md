---
mode: agent
description: "Review changes, validate the Jekyll build, then commit on a branch off develop, open a PR into develop, wait for CI and merge with a merge commit"
date: 2026-05-18T12:00:00.000Z
lastmod: 2026-12-14T12:00:00.000Z
---

# Commit & Publish — BASH Consultants

When invoked with `/commit-publish`, walk through the publish workflow: review → validate → document → branch and commit → pull request → CI green → merge commit. A merge into `develop` deploys the staging environment; production deploys when `develop` is promoted to `main` (`docs/branching.md`). Nothing is pushed to `develop` or `main` directly.

## Steps

### 1. Review Changes

```bash
git status --short
git diff --stat
```

Classify each changed file: `post | page | service | config | extension | ci | docs`.
Refuse to proceed if any file contains literal secret prefixes (`ghp_…`, `sk-…`, `AKIA…`). Surface unexpected items: generated `_site/`, large binaries, `Gemfile.lock` deletions.

### 2. Validate

For Jekyll changes (`_*.yml`, `_includes/**`, `_layouts/**`, `pages/**`, `*.md`):

```bash
docker-compose up -d jekyll
docker-compose exec -T jekyll bundle exec jekyll build \
  --config '_config.yml,_config_dev.yml'
```

For `extension/` changes:

```bash
cd extension && npm run lint && npm run compile
```

Stop on failure.

### 3. Update Documentation

Update `README.md` in any touched directory. Update root `README.md` only for user-visible changes. Do not edit `CHANGELOG.md`: release-please writes it from the Conventional Commit subjects when a release is cut, so the commit subject in step 4 is the changelog entry.

### 4. Branch and commit

```bash
git fetch origin
git switch -c <type>/<slug> origin/develop    # feature/ fix/ docs/ refactor/ test/ chore/
git add -A
git commit -m "<type>(<scope>): <imperative subject>

<body explaining why>"
```

Types: `feat fix docs refactor chore ci`. Scopes: `posts pages services config extension prompts docs`.

### 5. Pull request, CI, merge

```bash
git push -u origin HEAD
gh pr create --fill --base develop
gh pr checks --watch            # ci.yml, build-validate.yml and the Azure stack build must be green
gh pr merge --merge             # merge commit only — never --squash, --rebase or --admin
```

If CI is red, push another commit to the branch; never force-push. Neither branch is protected here, so the merge-commit rule is yours to keep. The merge deploys the staging environment; the change reaches production with the next promotion of `develop` to `main`.

### 6. Verify

```bash
sleep 60
gh run list --workflow azure-swa.yml --branch develop --limit 1   # the staging deploy; its summary has the URL
curl -s <staging-url>/version.json   # expect this merge's commit
```

## Output to User

```markdown
## Release Summary — <YYYY-MM-DD>

### Changes
- <bullet>

### Validation
| Check | Result |
|---|---|
| Jekyll build | ✅ |
| Extension lint+compile | ✅ / N/A |
| Secret scan | ✅ |

### Commit
- PR: <url>
- CI: ✅
- Merged (merge commit): <sha>
- Deployment: staging (production on the next promotion)
```

## Hard Rules

- Never commit `_site/`, `node_modules/`, or `vendor/`.
- Never push tags before the commit.
- Never push to `main` directly, and never force-push any branch.
- Roll forward, never rewrite history.
