---
title: "How to review a cloud architecture proposal"
sub-title: "White paper 5 of 5 in Enterprise architecture for small business"
description: A method for owners and CFOs to judge any cloud design they are handed, by tracing each part to a requirement and asking for the evidence behind it
excerpt: You do not need to be a cloud architect to review a cloud design. Ask one question of every component, then ask for four documents.
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: whitepapers
topic_label: "White papers"
level: intermediate
order: 50
permalink: /tools/business/reviewing-a-cloud-proposal/
tags: [white-paper, cloud, architecture-review, vendor-management, cost-management, small-business]
keywords:
  - how to evaluate a cloud proposal
  - cloud architecture review checklist
  - questions to ask a cloud consultant
  - well-architected framework review
  - architecture decision records
  - avoid cloud vendor lock-in
  - what a cloud certification tells you
lastmod: 2026-12-13T12:00:00.000Z
mermaid: false
sidebar:
  nav: toolkit
---

Sooner or later someone hands you a cloud design: a vendor, a managed service provider, a partner, or your own information technology (IT) lead. It arrives as a diagram full of icons and a monthly estimate, and you are asked to approve it. You do not need to be a cloud architect to review it well. You need one question, asked of every component, and four documents, asked for at the end.

This paper is the method, written for the owner, chief financial officer (CFO) or controller who signs the order, and for the IT lead who wants a design to survive that review. It closes the series by gathering the questions from the first four papers into one checklist.

## Executive summary

- **Start from your requirements, not the diagram.** A proposal that does not restate your requirements was written for someone else.
- **Ask of every component: which requirement forces this?** Anything no requirement forces is cost and complexity you are paying for by choice.
- **Watch for both failure modes.** Over-built designs buy capacity nobody asked for; under-built ones skip the controls an auditor will ask about.
- **Ask for four documents:** decision records, a cost model with sources, a recovery plan with a rehearsal date, and an exit plan.
- **A certification shows breadth, not fit.** It tells you what a person has studied, not what they will recommend for your business.

## Start from your requirements

Before you open the proposal, write one page of requirements in your own words. It is the yardstick for everything that follows:

- **Who uses it, and when.** Number of users, locations, working hours, seasonal peaks.
- **How much downtime and data loss you can accept.** The recovery time objective (RTO) and recovery point objective (RPO) from [[Pricing downtime: what resilience is worth]].
- **Where data must live.** Contracts, insurers and regulators often decide this for you.
- **What must be provable.** Audit trail, access reviews, retention periods.
- **What it may cost.** A monthly range, and who approves overruns.
- **Who will run it.** The skills your team has today, not the skills it might hire.
- **What it must connect to.** The plant, the bank, the payroll provider, the systems that are not moving.

Then read the proposal's first section. If it does not repeat these back, in your terms, ask for a revision before you read any further.

## Ask one question of every component

Go through the design one box at a time and fill in a table like this one. The proposer should be able to fill most of it in for you:

| Component | Requirement that forces it | Simpler option considered | Why it was rejected |
|---|---|---|---|
| (for example) Managed Kubernetes cluster | (which line of your requirements page?) | Managed container hosting | (the reason, in a sentence) |

A component with no requirement behind it is not wrong by definition, but it is a choice, and choices cost money every month. A good proposer welcomes this table because it is the fastest way to show their reasoning.

## Signs of an over-built design

Some designs answer every requirement with the biggest service on the shelf. They look impressive in a presentation and cost more every month than the problem needs. Common signs:

- **Kubernetes for a team that has never run it**, when a managed container service or a web app service would carry the same workload.
- **Active-active across two regions** for a system the business can do without for four hours.
- **A globally distributed non-relational (NoSQL) database for the general ledger**, which needs relational guarantees instead; see [[Where the general ledger should live]].
- **A private circuit to the plant** for a few messages a minute; see [[From plant floor to cloud ERP: a hybrid design]].
- **Premium tiers everywhere**, with no line in the requirements that asks for premium features.
- **"Future-proof"** as the only justification. Every design can be extended later; paying now for a future that may not arrive is a choice to make explicitly.

## Signs of an under-built design

The opposite failure is quieter and more dangerous, because it shows up later, at audit time or on the worst day of the year:

- **Backups with no restore test on record.**
- **One shared administrator account**, or administrators without multi-factor authentication (MFA).
- **A database reachable from the internet.**
- **No budget alerts**, or alerts sent to nobody in particular.
- **No central logging**, so nobody can answer "who changed this, and when?"
- **No governance layer at all**, so every rule depends on everyone remembering it; see [[The cloud charter: governance before workloads]].

## Review it through five lenses

Microsoft's Well-Architected Framework, and its equivalents at Amazon Web Services (AWS) and Google Cloud, judge a design against five concerns. They make a good set of review questions:

| Lens | Ask |
|---|---|
| **Reliability** | What happens when a datacenter, a region or a dependency fails? When was recovery last rehearsed? |
| **Security** | Who can administer it, how is sign-in protected, and what is reachable from the internet? |
| **Cost optimization** | What does it cost per month at today's usage, and at twice today's? Which line dominates? |
| **Operational excellence** | How are changes deployed, reviewed and rolled back? Who is alerted, and for what? |
| **Performance efficiency** | How does it handle month-end or seasonal peaks, and what does it cost when idle? |

The five lenses compete. A second region raises reliability and cost. Private networking raises security and operational effort. A good proposal says which trade-offs it made and why; a weak one claims to maximize all five.

## Ask for four documents

The diagram is the least useful part of a proposal. Ask for these instead:

1. **Decision records.** A short note for each choice that would be expensive to reverse: the database, the hosting model, the network design, the recovery pattern. Each names the options considered, the one chosen, the requirement that decided it, and the consequences. It is the architecture's audit trail.
2. **A cost model with sources.** Every line tied to a published list price, with the quantity and the assumption behind it. Cloud providers publish their prices, Azure's even through a public price list that needs no account, so every number can be checked. A total without its meters is an opinion.
3. **A recovery plan with a rehearsal date.** Targets, the chosen pattern, the steps, the people, and the date the restore will first be timed.
4. **An exit plan.** How you would move this system to another provider, or bring it in-house, and what that would cost. Designs built on open databases, containers and infrastructure as code (IaC) that you hold in your own repository are far easier to leave. You should own what you pay for, and be able to leave with it.

## What a certification tells you, and what it does not

Proposals often lean on credentials. Microsoft's **Azure Solutions Architect Expert** credential is a good example of what one can and cannot tell you. Earning it takes two exams: AZ-104, on administering Azure, and AZ-305, on designing solutions across identity, governance and monitoring, data storage, business continuity, and infrastructure. That is real evidence of breadth on one platform.

It does not tell you whether the person will recommend the simplest design that meets your requirements, whether they understand your month-end, or when they would advise against Azure altogether. The certification's own domains make a useful checklist, though: a complete proposal should say something specific about each of those four areas. Ask the person behind the credential how they decided, not what they know.

## How the review plays out

| Step | Typical time | Outcome |
|---|---|---|
| Write your requirements page | 1–2 hours | The yardstick, in your words |
| Read the proposal against it | 2–4 hours | The component table, with gaps marked |
| Review meeting with the proposer | 1–2 hours | Gaps answered or turned into changes |
| Ask for the four documents | 1–2 weeks | Evidence you can file, audit and revisit |

## Watch-outs

- **Reviewing the diagram instead of the reasoning.** Icons do not show trade-offs. The component table does.
- **Comparing two proposals on total price alone.** Compare what each one meets: a cheaper design that misses your recovery target is not cheaper.
- **Accepting "best practice" as a reason.** Best practice for whom? Ask which of your requirements it serves.
- **Skipping the exit plan because the relationship is good.** Plans for leaving are easiest to write while everyone is getting along.

## The reviewer's checklist

- The proposal restates our requirements, in our words.
- Every component traces to a requirement, or is marked as a deliberate choice.
- No component is premium, multi-region or specialized without a requirement behind it.
- Administrators use MFA; no database is reachable from the internet; logs are central.
- Budget alerts go to a named person.
- RPO and RTO are stated, and a restore rehearsal is scheduled.
- Decision records exist for every hard-to-reverse choice.
- The cost model shows its meters, quantities and sources.
- An exit plan exists, and the infrastructure code lives in a repository we own.

## Sources

- Microsoft, [Azure Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/) — the five pillars and their trade-offs.
- Microsoft, [Architecture decision record](https://learn.microsoft.com/azure/well-architected/architect-role/architecture-decision-record) — what a decision record contains.
- Microsoft, [Azure Retail Prices REST API](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices) — the public price list behind a sourced cost model.
- Microsoft, [AZ-305 study guide](https://learn.microsoft.com/certifications/resources/study-guides/az-305) — the design domains the expert credential covers.

## The series in one page

This paper closes *Enterprise architecture for small business*. The five papers, in order:

1. [[The cloud charter: governance before workloads]] — who may act, where, and on whose budget.
2. [[Where the general ledger should live]] — choosing a database by the books' requirements.
3. [[Pricing downtime: what resilience is worth]] — recovery targets, availability arithmetic and the cost of being down.
4. [[From plant floor to cloud ERP: a hybrid design]] — connecting the systems that stay on-site.
5. This paper — judging any design you are handed.

## Get a second opinion

If you have a proposal on your desk and the component table has more blanks than answers, a second opinion before you sign costs far less than a year of paying for the wrong design. Our [[IT strategy]] work includes an outside review of a proposal before you sign. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
