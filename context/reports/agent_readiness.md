# Agent readiness

> Each member repository against [`_data/org/standard.yml`](../../_data/org/standard.yml), the agent-readiness subset of the hub's Universal Project Standard, as findings in the shape of bamr87/README's survey. Fix a gap in the repository that owns it; the hub kit named under a gap seeds the fix.

| Repository | Commit | Must | Should |
|---|---|---:|---:|
| bash-365/bash-365.com | `working tree` | 0 | 0 |
| bash-365/bash-365-apex | `3dc5fb6fcf06` | 0 | 0 |
| bash-365/csv-vscoode | `6978098dffd7` | 0 | 3 |

## bash-365/bash-365.com

Meets every check.

## bash-365/bash-365-apex

Meets every check.

## bash-365/csv-vscoode

- **ORG-REPO-02** (warn, UPS-REPO-14) SECURITY.md and CONTRIBUTING.md exist: missing: SECURITY.md. Add them from the hub's community kit (bash-365 repos do not inherit bamr87/.github's defaults: those reach only bamr87-owned repositories).
- **ORG-GOV-01** (warn, UPS-WORK-16) A constitution says what must always hold: missing: docs/constitution.md. Seed docs/constitution.md and docs/amendments/ from the hub's governance kit.
- **ORG-GOV-02** (warn, UPS-QA-50) A feature catalog lists what the repo does: missing: features/features.yml. Add features/features.yml (schema features/v1) with one entry per user-facing capability.
