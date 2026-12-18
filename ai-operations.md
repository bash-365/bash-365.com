---
title: How an AI-augmented practice runs
description: How BASH Consulting runs on AI every day — governed prompts, written rules, and human-approved agent workflows a Denver SMB can copy
excerpt: The operating model behind this practice — governed prompts, instruction files as editorial law, agents that draft, and humans who approve.
layout: default
preview: /assets/images/previews/prompts-are-the-new-command-line.png
sidebar:
  nav: dynamic
keywords:
  - AI-augmented consulting
  - AI governance for small business
  - Denver AI consultant
  - human in the loop AI
  - AI workflow governance
  - AI adoption for SMBs
  - governed AI prompts
categories:
  - about
  - ai
tags:
  - ai
  - operations
draft: false
date: 2026-07-06T12:00:00.000Z
lastmod: 2026-12-18T12:00:00.000Z
permalink: /ai-operations/
slug: ai-operations
---

## The question you're really asking

When a small or medium-sized business (SMB) owner asks us about artificial intelligence (AI), the question underneath is usually simpler: can I trust this to do real work without embarrassing me in front of a client, a regulator, or my own staff? Fair question. Any consultant can tell you AI will save you money. Fewer can walk you through the operation where they stake their own name on it every day. This page is that walkthrough — how this practice actually runs, and why the same structure is what we'd build for you.

## Rules live in files, not in someone's head

The foundation isn't a chatbot. It's a set of written rule files, stored in the same repository as the website itself, that define what "good" means here: who our reader is, what tone we use, which phrases are banned, how page metadata must be structured, what every article needs before it can publish. When an AI agent — or a person — works on a page, the rules for that kind of page load automatically and carry the same weight an editor's red pen would.

That one decision changes everything downstream. Quality stops depending on who's working or what they remembered to ask for. If a rule is wrong, we fix the file once and every future piece of work inherits the fix. A law office could run engagement letters this way; a clinic could run patient communications this way, with its privacy obligations written into the rules rather than left to memory.

## One playbook instead of a thousand chats

Most businesses experimenting with AI accumulate a scatter of one-off chat sessions: different wording each time, no record of what worked, results that vary by person and by day. We run the opposite model. Every recurring task — drafting an article, reviewing one for structure and search visibility, refactoring code, generating tests, publishing a release — has a written prompt with a defined role, inputs, and quality bar. The prompts are version-controlled, reviewed when they change, and executed the same way by anyone, through the [toolkit we've published](/tools/).

The result is that AI output here is repeatable. The tenth article gets the same editorial scrutiny as the first, because the scrutiny is written down.

## Agents draft, people approve

On any given week, several kinds of agents touch this site. One drafts articles from the writing playbook. Another reviews drafts against the rule files, carrying notes on past editorial decisions between sessions so the same correction doesn't have to be made twice. A pipeline generates each article's banner image from its own title and description. And before anything reaches the public site, continuous integration (CI) — the automated build-and-check step documented in the [GitHub Actions documentation](https://docs.github.com/en/actions) — rebuilds the entire site and blocks the release if anything is broken.

What no agent can do is publish. A person reads every change before it merges. That's not a temporary training-wheels arrangement; it's the design. AI compresses the hours between idea and finished draft. Judgment about what represents this firm stays human.

## Every scheduled agent needs an owner who still exists

In December 2026 we found two of our own scheduled agents failing before they started: the daily one that writes from our recent work, and the weekly one that audits this repository against its own rules. Nothing was wrong with the agents or their instructions. Each run stopped at the door with a message that the workflow was started by a non-human actor that could not be found.

The cause was ordinary. A scheduled run is attributed to the last person who edited its schedule, and for four of our agents that person was a former account, one we had since renamed. The agent's login check looked the account up, found nobody, and refused to continue. A [commit on our own repository](https://github.com/bash-365/bash-365.com/commit/6cd5c40) records the fix: a person with write access nudged each of the four schedules by one minute, which makes that person the owner of record. GitHub documents this behavior in its notes on [scheduled workflows](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows#schedule).

The lesson for a business is not about GitHub. Any automation that runs on a timer acts in someone's name, and that name is a dependency like any other. When an employee leaves, a login is renamed, or a vendor account is consolidated, the invoice run, the nightly export or the weekly report can stop quietly, and nobody notices until the output is missing. We had the guardrail we describe above, a person approves everything that publishes, and it did its job: nothing wrong shipped. What it could not do was tell us the work had stopped.

So we added one line to the practice. Every scheduled agent has a named owner on record, and that owner is checked whenever someone joins, leaves or changes accounts. For your own operation, list each recurring automated job, write the person it runs as next to it, and put that list on your offboarding checklist. It is a half-hour exercise, and it turns a silent stoppage into a line item someone owns.

## Deterministic foundations under the AI

There's a quieter principle holding this together: if a step can be a script, it's a script. The site itself is a static build — the same input produces the same output, every time. The tool tables on our toolkit page are generated by a script that reads the actual source files, so the marketing can't drift from the reality. AI is spent where judgment is needed — drafting, reviewing, deciding — and plain deterministic automation handles everything repetitive underneath it.

That split is the part most AI pitches skip, and it's the part that protects you. Deterministic steps fail loudly and predictably; you want them under anything a model touches. When we scope AI work for a client, the first exercise is drawing that line through your process — which steps need judgment, and which just need to run the same way every time.

## What this means for your business

You don't need our tools to benefit from this model. You need the shape of it: written rules for what good output looks like, versioned playbooks for recurring tasks, automation that checks work before it ships, and a named person who approves anything that reaches a customer. Whether the process is proposals at a design firm, order confirmations at a distributor, or donor letters at a nonprofit, the structure is the same — and it's the difference between AI as a capability and AI as a liability.

If you're weighing whether AI belongs in your operation, start with a conversation about one process you'd like to run this way. We'll tell you honestly whether it's a fit — and see [[AI solutions and intelligent automation]] for how we scope that work.

<a href="/contact/" class="btn btn-primary btn-lg px-4">Book a free consultation</a>
