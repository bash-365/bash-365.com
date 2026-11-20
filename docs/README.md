# bash-365.com documentation

Human docs beyond the README, one topic per file. Start with the root [`README.md`](../README.md); agent instructions and the exact commands are in the root agent file.

| Where | What |
| --- | --- |
| [`automation.md`](automation.md) | This page documents the repo's automation: the GitHub Actions workflows and the Azure Functions app in api/ that powers the site's AI chat widget. |
| [`constitution.md`](constitution.md) | The rules every change to this repo must satisfy, whoever makes it — a human or an AI agent. Amended only through a numbered record in [`amendments/`](amendments/). |
| [`content-loop.md`](content-loop.md) | One new article every other day, drawn from what the practice actually did — commits, pull requests, AI sessions, tools built. |
| [`design-tokens.md`](design-tokens.md) | The site states its theme in the zer0-mistakes design kit's format: `zer0.design.json` names the skin and the modes, `design/bash.tokens.json` holds the values that are BASH's own, and a script builds those into one stamped stylesheet the design layer reads. |
| [`domains-and-email.md`](domains-and-email.md) | This page documents the BASH domain portfolio and email architecture in the Microsoft 365 tenant, including the 2026-08 MX outage and its standing… |
| [`linkedin-api-application.md`](linkedin-api-application.md) | The text we submit for the LinkedIn Developer application. |
| [`preacher-findings.md`](preacher-findings.md) | Deterministic gates: python3 scripts/doctrine_check.py → PASS (0 errors, 0 warnings, 1 registered check over 82 files). |
| [`preview-images.md`](preview-images.md) | How the AI-generated banner images for posts and section pages work, and the rules that keep frontmatter, filenames, and the generator in sync. |
| [`the-preacher.md`](the-preacher.md) | The site sells a doctrine. |
| [`adr/`](adr/README.md) | Architecture decision records — one numbered file per architectural decision. |
