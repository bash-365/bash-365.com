# Agent readiness

> Each member repository against [`_data/org/standard.yml`](../../_data/org/standard.yml), the agent-readiness subset of the hub's Universal Project Standard, as findings in the shape of bamr87/README's survey. Fix a gap in the repository that owns it; the hub kit named under a gap seeds the fix.

| Repository | Commit | Must | Should |
|---|---|---:|---:|
| bash-365/bash-365.com | `working tree` | 0 | 0 |
| bash-365/bash-365-apex | `3dc5fb6fcf06` | 0 | 0 |
| bash-365/csv-vscoode | `bf0658761799` | 0 | 3 |
| bash-365/label-studio | `e8b2d2360367` | 1 | 0 |
| bash-365/bashos | `3abd38c71431` | 0 | 2 |
| bash-365/.github | `a0155d6337ea` | 6 | 4 |

## bash-365/bash-365.com

Meets every check.

## bash-365/bash-365-apex

Meets every check.

## bash-365/csv-vscoode

- **ORG-REPO-02** (warn, UPS-REPO-14) SECURITY.md and CONTRIBUTING.md exist: missing: SECURITY.md. Add them from the hub's community kit (bash-365 repos do not inherit bamr87/.github's defaults: those reach only bamr87-owned repositories).
- **ORG-GOV-01** (warn, UPS-WORK-16) A constitution says what must always hold: missing: docs/constitution.md. Seed docs/constitution.md and docs/amendments/ from the hub's governance kit.
- **ORG-GOV-02** (warn, UPS-QA-50) A feature catalog lists what the repo does: missing: features/features.yml. Add features/features.yml (schema features/v1) with one entry per user-facing capability.

## bash-365/label-studio

- **ORG-CI-01** (error, UPS-QA-20) ci.yml calls the hub's shared standard-ci gate: ci.yml does not call the hub's standard-ci.yml. Make .github/workflows/ci.yml a thin caller of bamr87/bamr87/.github/workflows/standard-ci.yml at a pinned major tag. Hub: `tools/fanout.sh --kit standardize --target label-studio --artifacts ci`.

## bash-365/bashos

- **ORG-AGENT-06** (warn, UPS-DOC-08) AGENTS.md stays within the 2,000-word budget: 3230 words. Move detail into docs/ or .github/instructions/ and link it; AGENTS.md is loaded into every session.
- **ORG-BRAIN-01** (warn) The agent file points at the org brain: the agent file does not point at the org brain. Add one line under Fleet context: org-wide context (who BASH is, the rules, every org repo's card) lives in the org brain, https://github.com/bash-365/bash-365.com/tree/main/brain.

## bash-365/.github

- **ORG-AGENT-01** (error, UPS-AGENT-07) A root AGENTS.md is the canonical agent file: no root AGENTS.md. Create AGENTS.md from the hub's templates/sdlc/AGENTS.template.md and move the rules out of CLAUDE.md into it.
- **ORG-AGENT-02** (error, UPS-AGENT-07) AGENTS.md carries the six fleet headings: no AGENTS.md to read. Add the missing ## headings: What this repo is, Stack & commands, Layout, Conventions, Fleet context, Standard deviations.
- **ORG-AGENT-03** (error, UPS-AGENT-08) CLAUDE.md is a short pointer that imports @AGENTS.md: no CLAUDE.md. Replace CLAUDE.md with the hub's templates/sdlc/CLAUDE.template.md: an @AGENTS.md import, no rules of its own, at most 20 non-blank lines.
- **ORG-AGENT-05** (error, UPS-AGENT-04) The do-nots are explicit: no agent file. State in AGENTS.md: never push to main, never commit secrets, never edit generated files by hand.
- **ORG-REPO-01** (error, UPS-REPO-01) README.md and LICENSE exist: missing: LICENSE. Add the missing file; the hub's standardize kit seeds both.
- **ORG-REPO-02** (warn, UPS-REPO-14) SECURITY.md and CONTRIBUTING.md exist: missing: SECURITY.md, CONTRIBUTING.md. Add them from the hub's community kit (bash-365 repos do not inherit bamr87/.github's defaults: those reach only bamr87-owned repositories).
- **ORG-GOV-01** (warn, UPS-WORK-16) A constitution says what must always hold: missing: docs/constitution.md. Seed docs/constitution.md and docs/amendments/ from the hub's governance kit.
- **ORG-GOV-02** (warn, UPS-QA-50) A feature catalog lists what the repo does: missing: features/features.yml. Add features/features.yml (schema features/v1) with one entry per user-facing capability.
- **ORG-CI-01** (error, UPS-QA-20) ci.yml calls the hub's shared standard-ci gate: no .github/workflows/ci.yml. Make .github/workflows/ci.yml a thin caller of bamr87/bamr87/.github/workflows/standard-ci.yml at a pinned major tag.
- **ORG-BRAIN-01** (warn) The agent file points at the org brain: the agent file does not point at the org brain. Add one line under Fleet context: org-wide context (who BASH is, the rules, every org repo's card) lives in the org brain, https://github.com/bash-365/bash-365.com/tree/main/brain.
