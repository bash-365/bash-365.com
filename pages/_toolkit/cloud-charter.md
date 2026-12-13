---
title: "The cloud charter: governance before workloads"
sub-title: "White paper 1 of 5 in Enterprise architecture for small business"
description: Why a small business should set cloud governance before its first workload, and the four decisions that keep the bill, the access and the audit in order
excerpt: Surprise cloud bills and cloud audit findings often trace back to rules nobody wrote down. Write the charter first, as code, and let every workload inherit it.
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: whitepapers
topic_label: "White papers"
level: intermediate
order: 10
permalink: /tools/business/cloud-charter/
tags: [white-paper, cloud, governance, azure, cost-management, small-business]
keywords:
  - cloud governance for small business
  - cloud landing zone small business
  - cloud cost allocation tags
  - Azure Policy small business
  - cloud budget alerts
  - segregation of duties in the cloud
  - cloud audit trail
lastmod: 2026-12-13T12:00:00.000Z
mermaid: true
sidebar:
  nav: toolkit
---

Surprise cloud bills and cloud audit findings often share one cause: the first workload arrived before anyone decided who may build, where, and on whose budget. The cloud lets anyone with a login create billable resources in seconds, and its defaults are permissive. Rules written after the fact become exceptions, rework and the occasional outage.

A cloud charter is those decisions, written down as code before the first server exists. This paper is for the owner, chief financial officer (CFO) or controller who will sign off on a move to the cloud, and for the information technology (IT) lead who has to explain why the first two weeks of the project are spent on things that are not the application.

## Executive summary

- **Governance is cheaper before workloads than after.** A rule applied to an empty environment costs an afternoon. The same rule applied to running systems costs a project.
- **A charter answers four questions:** who may act, how the environment is divided, what is never allowed, and who pays.
- **Each answer has a finance twin.** Roles are segregation of duties, policy is a preventive control, the activity log is the audit trail, and tags are cost centers.
- **It is right-sized, not enterprise-sized.** For a business of 5–200 people, designing and deploying a charter typically takes 2–4 weeks.
- **Budgets alert; they never stop spending.** A named person owns every alert, or the alert is decoration.

## Why governance comes first

Three failures show up again and again in small cloud estates, and each one is cheap to prevent and expensive to unwind.

- **The orphan.** A server, a database or a storage account nobody can explain. It has no owner, so nobody dares delete it, and it bills every month. Untagged resources are the cloud's suspense account: money moving with no line to post it to.
- **The test that became production.** A trial environment, built with broad access for speed, quietly starts holding real customer or payroll data. Its access was never reviewed because it was "just a test."
- **The convenient region.** A workload lands in whatever region the first engineer picked. Months later a customer contract or an insurer asks where the data lives, and the answer is wrong.

None of these is a technology problem. Each is a missing decision, made by default instead of on purpose.

## The four questions a charter answers

The examples use Microsoft Azure names, with the Amazon Web Services (AWS) and Google Cloud equivalents alongside, because the decisions are the same on every platform.

| Question | Cloud mechanism | Finance twin |
|---|---|---|
| Who may act? | Microsoft Entra ID groups and role-based access control (RBAC); Google Cloud Identity and Access Management (IAM); AWS IAM Identity Center | Segregation of duties and approval limits |
| How is the estate divided? | Management groups, subscriptions and resource groups; AWS Organizations accounts; Google Cloud folders and projects | Legal entities, departments and the chart of accounts structure |
| What is never allowed? | Azure Policy; AWS service control policies; Google Cloud organization policies | Preventive controls on the close checklist |
| Who pays? | Tags, budgets and cost reports; AWS cost allocation tags; Google Cloud labels | Cost centers and departmental budgets |

### Who may act

Grant access to groups, never to individual people. When someone changes roles, you change one membership instead of hunting through a dozen permissions. Give each group the narrowest role that does the job, at the narrowest scope: a group that reads invoices in one storage account does not need to read the whole subscription.

Azure keeps two separate role systems, and the difference matters at audit time. Directory roles (such as Global Administrator) manage people and sign-in. Resource roles (such as Owner, Contributor and Reader) manage infrastructure. The person who can reset passwords should rarely be the person who can delete the Enterprise Resource Planning (ERP) database.

Three rules close most gaps:

- **Multi-factor authentication (MFA) for every administrator**, no exceptions, plus two emergency "break-glass" accounts that are stored offline, excluded from the usual sign-in rules, and raise an alert when used.
- **Software gets its own identity.** A managed identity lets an application reach a database or a key vault without a stored password, so there is no secret in a configuration file to leak.
- **Maker-checker for production.** The person who writes a change to production is not the person who approves it. Your accounts payable team already works this way; your cloud should too.

### How the estate is divided

A small business needs far less hierarchy than the enterprise reference diagrams suggest. A shape that fits most firms of 5–200 people:

```mermaid
flowchart TB
    T[Microsoft Entra tenant<br/>one per company] --> MG[Management group<br/>company rules live here]
    MG --> P[Platform subscription<br/>network, logs, shared services]
    MG --> PR[Production subscription]
    MG --> NP[Non-production subscription]
    PR --> RG1[Resource group: ERP]
    PR --> RG2[Resource group: file storage]
    NP --> RG3[Resource group: ERP test]
```

Separate subscriptions give you separate bills and separate blast radius, the way separate bank accounts keep payroll apart from operating cash. Resource groups hold things that live and die together, so retiring a system is one deletion, not an archaeology project.

### What is never allowed

Policy turns a rule into a control that runs on every deployment, whoever is deploying. Good first rules for a small business:

- **Allowed regions**, matched to where your contracts and insurers expect data to live.
- **A required cost-center tag** on every resource, so nothing bills without an owner.
- **No public network access to databases**, so the ledger is never one setting away from the internet.
- **Approved sizes in non-production**, so a test cannot quietly run on an expensive machine for months.
- **Logs sent to one central workspace**, so the audit trail is in one place when someone asks for it.

Roll every rule out in two steps. First run it in **audit mode**, which reports violations without blocking anyone, the way a new control runs in parallel before the team relies on it. Then switch it to **enforce** once the report is clean and every exception has a named owner and an end date.

### Who pays

Tags are your chart of accounts in the cloud. Choose two or three that match how finance already reports (cost center, environment, owner), require them with policy, and the monthly cloud invoice can be allocated the same way payroll is.

Budgets are the other half, with one warning that belongs in every board pack: **a cloud budget sends an alert; it does not stop spending.** Set alerts at 50% and 80% of the monthly figure, and at 100% of the forecast, and send them to a person who has the authority to act, not to a shared mailbox. Review the cost report by tag beside the general ledger each month. Untagged spend should trend to zero, like a suspense account at close.

## The charter is code

Every rule above is written as infrastructure as code (IaC), in a language such as Bicep or Terraform, kept in version control and changed through review. That gives you what finance already expects from the ledger: every change has an author, a reviewer, a date and a reason, and the current state can be rebuilt from the record. Assigning the required-tag rule to one resource group, for example, is one reviewed command rather than a setting someone clicked:

```bash
az policy assignment create \
  --name require-cost-center \
  --policy 871b6d14-10aa-478d-b590-94f262ecfa99 \
  --params '{"tagName": {"value": "cost-center"}}' \
  --scope "/subscriptions/<subscription-id>/resourceGroups/rg-erp-prod"
```

The long identifier is Microsoft's built-in policy *Require a tag on resources*. The technical detail of building the whole foundation this way is in [[Cloud landing zones and infrastructure as code]].

## How it plays out

| Phase | Typical duration | What happens | Who decides |
|---|---|---|---|
| Decisions on paper | Week 1 | Who needs access to what; where data must live; which cost centers to tag; who approves production changes | Owner or CFO, with the IT lead |
| Build as code | Weeks 1–3 | Hierarchy, identity groups, policy in audit mode, budgets, central logging | IT lead or partner |
| Enforce | Weeks 2–4 | Switch policy to enforce; record every exception with an owner and an end date | IT lead, approved by finance |
| Run | Monthly and quarterly | Cost review by tag each month; access review each quarter | Controller and IT lead |

The first workload can move as soon as the charter enforces. Every workload after it lands in a place that is already governed, which is the whole point.

## Watch-outs

- **Enforcing before auditing.** A rule switched straight to enforce blocks legitimate work on day one, and people learn to route around controls. Audit first, always.
- **Resources the platform creates for you.** Some managed services create helper resources automatically, without your tags. Plan for them with a tag-inheritance policy or a documented exemption before you enforce.
- **An alert nobody owns.** A budget alert sent to a distribution list is an alert nobody acts on. Name the person.
- **Copying the enterprise diagram.** A reference architecture for a 5,000-person company has layers a 50-person company will never use. Every layer you add is one more thing to govern.

## Questions to ask before you sign off

- Can we list every person and every application with administrator rights, today?
- Which region holds our data, and does that match our contracts and insurance?
- What is the monthly budget, who receives the alert, and what will they do when it fires?
- If an auditor asks who changed a production setting last quarter, how long does the answer take?
- Can we rebuild the environment's rules from version control, or only from someone's memory?

## Sources

- Microsoft, [What is an Azure landing zone?](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/) — the platform and application landing-zone model.
- Microsoft, [Azure Policy overview](https://learn.microsoft.com/azure/governance/policy/overview) — policy effects, assignment scope and compliance.
- Microsoft, [Create and manage budgets](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets) — budget thresholds and alerts.
- AWS, [Organizing your AWS environment using multiple accounts](https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html) — the same principles on AWS.

## Next in the series

A charter governs where your systems live. The next paper, [[Where the general ledger should live]], applies the same requirement-first thinking to the most important data you own.

## Start with the decisions

If your first cloud workload is already running without a charter, the fix is still short: inventory what exists, tag it, and bring the rules in through audit mode before you enforce. Governance is part of our [[Cloud architecture]] design work, and the move itself is covered in [[Moving to the cloud: a small-business playbook]]. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
