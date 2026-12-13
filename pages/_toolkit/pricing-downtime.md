---
title: "Pricing downtime: what resilience is worth"
sub-title: "White paper 3 of 5 in Enterprise architecture for small business"
description: How a small business can set recovery targets, do the availability arithmetic, and price disaster recovery against the real cost of downtime and data loss
excerpt: Any system can be made more available. The question is whether the next nine is worth its price to your business, and that is a finance question.
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: whitepapers
topic_label: "White papers"
level: intermediate
order: 30
permalink: /tools/business/pricing-downtime/
tags: [white-paper, disaster-recovery, business-continuity, rto-rpo, cloud, small-business]
keywords:
  - cost of downtime small business
  - disaster recovery cost justification
  - RPO and RTO explained
  - cloud availability SLA math
  - pilot light vs warm standby
  - business continuity planning SMB
  - composite SLA calculation
lastmod: 2026-12-13T12:00:00.000Z
mermaid: false
sidebar:
  nav: toolkit
---

Any system can be made more available. A second datacenter, a second region, a hot standby that takes over in seconds: each one is for sale. The real question is whether the next layer of protection is worth its price to this business, and that is a finance question long before it is a technical one. Most owners ask it about insurance every year. Few ask it about the systems the business runs on.

This paper gives the owner, chief financial officer (CFO) or controller the arithmetic to ask it well: how to set recovery targets, what each "nine" of availability actually buys, how dependencies quietly lower it, and how to price disaster recovery (DR) against the cost of being down. It closes with the step that turns a plan into evidence: the timed restore.

## Executive summary

- **Two numbers come before any design.** How much data you can afford to lose, and how long you can afford to be down. The business sets both; the information technology (IT) team designs to them.
- **Each extra nine cuts the downtime budget tenfold**, and usually costs more than the last one.
- **Every dependency in the chain lowers availability.** Four services that are each very reliable add up to a system that is less reliable than any one of them.
- **Price resilience like insurance.** Compare each option's yearly cost with the loss it avoids, after filtering out every option that misses your targets.
- **A plan is a hope until it is timed.** Rehearse the restore, and write the measured numbers beside the promised ones.

## Two numbers before any design

**Recovery point objective (RPO)** is the maximum data loss you accept, measured in time. "We can afford to re-key at most 15 minutes of orders."

**Recovery time objective (RTO)** is the maximum time to restore service. "The Enterprise Resource Planning (ERP) system must be back within four hours."

Ask the people who feel the outage, not the people who run the servers. The controller knows what re-keying an hour of invoices costs. The plant or warehouse manager knows what an hour without the ERP does to shipping. Write their answers down as numbers.

Two more terms keep vendor conversations honest:

| Term | Means | Who sets it |
|---|---|---|
| **Service level agreement (SLA)** | A provider's contractual promise, with service credits if it misses | The cloud provider, per service and configuration |
| **Service level objective (SLO)** | Your own target for your own system | You and the business |

An SLA is not a design. The credit for a missed SLA is a fraction of a monthly bill; the cost of the outage is yours.

## What a nine buys

Availability is quoted as a percentage. Converted into time, the differences are easier to judge:

| Availability | Downtime allowed per year | Per average month |
|---|---|---|
| 99% | 3.65 days | 7.30 hours |
| 99.9% | 8.76 hours | 43.8 minutes |
| 99.95% | 4.38 hours | 21.9 minutes |
| 99.99% | 52.56 minutes | 4.38 minutes |
| 99.999% | 5.26 minutes | 26 seconds |

For many small businesses, 99.9% for the ERP, with planned maintenance outside working hours, is a sensible target. Very few need 99.999%, and almost no single-region design reaches it.

## Dependencies multiply

A request to your ERP passes through several services: the web front door, the application, the database, the secret store. If any one is down, the system is down, so their availabilities multiply. Four services at 99.99%, 99.95%, 99.99% and 99.99% give a composite of about **99.92%**, or roughly seven hours of allowed downtime a year. That is worse than any one of the four.

Redundancy works the other way. Two independent copies of the system behind one global entry point fail only when both fail at once, which in this example lifts the composite to about 99.99%. Two assumptions sit inside that number, and a careful reviewer will question both: that the copies fail independently (they often share a cause), and that switching over is instant (it takes minutes at best). The published SLA for each service also depends on how it is configured, so look up the current terms for exactly what you deploy.

## The recovery patterns

There are four classic ways to prepare for losing a whole region. Each trades money for speed:

| Pattern | What waits in the second region | Typical RTO | Typical RPO | Relative cost |
|---|---|---|---|---|
| **Backup and restore** | Backups only | Hours | Up to the backup interval | Lowest |
| **Pilot light** | Replicated data; servers built from code when needed | Tens of minutes to hours | Minutes | Low |
| **Warm standby** | Replicated data and a small running copy of the application | Minutes | Minutes | Medium |
| **Active-active** | A full copy serving customers all the time | Near zero | Near zero, if the database supports it | Highest |

Different failures need different protection, and the most common one is not a regional disaster:

| What fails | What protects you |
|---|---|
| A server or a disk | The provider's built-in redundancy |
| A datacenter | Zone-redundant services spread across datacenters in the region |
| A whole region | A second region and a rehearsed failover |
| A bad script, a mistaken delete, ransomware | Backups that are separate, versioned and protected from deletion |

The last row matters most. A mistaken `DELETE` replicates faithfully to every zone and every region. Only a backup taken before the mistake brings the data back.

## Price it like insurance

For each option, add its yearly cost to the loss it still leaves you exposed to, and compare. The expected yearly loss for a regional disaster is:

> chance of the disaster in a year × (hours down × cost of an hour down + hours of lost data × cost of re-keying an hour)

Here is a worked example. **Every number in it is an illustrative input, not a measured price or probability.** Replace each one with your own:

- Targets set by the business: RTO 4 hours, RPO 15 minutes
- An hour of downtime costs USD 8,000 (idle lines, missed shipments); re-keying an hour of lost transactions costs USD 5,000
- The chance of losing the whole primary region in a year: 2%

| Option | Extra yearly cost (USD) | Expected yearly loss (USD) | Total (USD) | Meets targets? |
|---|---|---|---|---|
| Backup and restore (RTO 8 h, RPO 60 min) | 600 | 1,380 | 1,980 | No |
| Pilot light (RTO 2 h, RPO 5 min) | 4,800 | 328 | 5,128 | Yes |
| Warm standby (RTO 30 min, RPO 5 min) | 9,600 | 88 | 9,688 | Yes |
| Active-active (RTO 3 min, RPO 0) | 30,000 | 8 | 30,008 | Yes |

Three lessons come out of that table, and each belongs in any DR proposal:

- **Targets filter before cost ranks.** The cheapest option overall misses both targets, so it is out, however attractive its total.
- **The gold option can be the wrong one.** Active-active costs about six times as much as pilot light to remove about USD 320 a year of expected loss.
- **Find where the decision flips.** The probability is the least certain input, so work out how wrong it would have to be. In this example warm standby only pays for itself if a regional disaster has more than a 40% chance each year. If an hour of downtime cost USD 50,000 instead, pilot light would still win, but warm standby would break even at about 6%.

This is an expected-value calculation a CFO will recognize. The value of writing it down is that every input can be challenged and replaced, and the decision changes visibly when it should.

## Rehearse, then write down what you measured

A recovery plan you have never timed is a hope. Rehearse the restore at least quarterly, on a copy, and record the measured numbers beside the promised ones:

| Date | Scenario | Promised RTO | Measured RTO | Promised RPO | Measured RPO | Lesson |
|---|---|---|---|---|---|---|
| (date) | Accidental deletion in the ERP database | 4 hours | (yours) | 15 minutes | (yours) | (yours) |

The restore itself is rarely the slowest part. Noticing the damage, deciding who may authorize the restore, and pointing the application at the restored database usually take longer, and they count toward your RTO. The small-business version of this discipline, with the 3-2-1 rule and the quarterly test, is in [[Backups and recovery that actually work]].

## How it plays out

| Phase | Typical duration | Outcome |
|---|---|---|
| Set targets | 1–2 weeks | RPO and RTO for each critical system, signed off by the business |
| Do the arithmetic | 1 week | Composite availability of the current design, and the gap to the target |
| Price the options | 1–2 weeks | A comparison of the recovery patterns that meet the targets, with inputs anyone can check |
| Build and rehearse | 2–8 weeks | The chosen pattern in place and one timed restore on record |

## Watch-outs

- **Treating the SLA as protection.** A service credit does not reimburse lost sales.
- **Assuming independence.** Two copies that share a network, an identity system or a deployment pipeline can fail together.
- **Decisions that can only be made on day one.** Some backup options, such as geo-redundant backup for Azure Database for PostgreSQL, can only be enabled when the server is created.
- **Forgetting the human steps.** Detection, decision and repointing the application are part of recovery time. Put names against each.

## Questions to ask before you approve a DR plan

- What are the RPO and RTO for each critical system, and who signed them off?
- What is the composite availability of the design, and which dependency limits it most?
- Which failures does the plan cover, and which does it explicitly not cover?
- What does each recovery option cost a year, and how was the cost of downtime estimated?
- When was the last timed restore, and how did the measured numbers compare with the promised ones?

## Sources

- Microsoft, [Azure Well-Architected Framework: reliability](https://learn.microsoft.com/azure/well-architected/reliability/) — defining targets and designing for failure.
- Microsoft, [Azure availability zones](https://learn.microsoft.com/azure/reliability/availability-zones-overview) — what zone redundancy protects against.
- Microsoft, [Service level agreements for online services](https://www.microsoft.com/licensing/docs/view/Service-Level-Agreements-SLA-for-Online-Services) — the current terms for each service.
- Cybersecurity and Infrastructure Security Agency (CISA), [Back up business data](https://www.cisa.gov/audiences/small-and-medium-businesses/secure-your-business/back-up-business-data) — baseline backup guidance for small and medium businesses.

## Next in the series

Resilience inside the cloud is half the picture for a manufacturer or distributor. The next paper, [[From plant floor to cloud ERP: a hybrid design]], connects the systems that stay on-premises.

## Put a price on your own downtime

If nobody has put a number on an hour without your ERP, that is the place to start, and it takes one meeting with the people who would feel it. Our [[Cloud architecture]] work sets recovery targets explicitly and tests the restore, not just the backup job. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
