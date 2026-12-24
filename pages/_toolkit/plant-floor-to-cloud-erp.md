---
title: "From plant floor to cloud ERP: a hybrid design"
sub-title: "White paper 4 of 5 in Enterprise architecture for small business"
description: How a manufacturer or distributor can run ERP in the cloud while plant systems stay on-site, with a link, queue and cutover plan that survive outages
excerpt: Moving the ERP to the cloud rarely moves the plant. Design the connection to fail safely, send messages instead of calls, and retire the old system one route at a time.
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: whitepapers
topic_label: "White papers"
level: intermediate
order: 40
permalink: /tools/business/plant-floor-to-cloud-erp/
tags: [white-paper, manufacturing, erp, integration, hybrid-cloud, small-business]
keywords:
  - hybrid cloud ERP manufacturing
  - MES to ERP integration
  - shop floor to cloud ERP
  - site-to-site VPN vs ExpressRoute
  - message queue ERP integration
  - legacy ERP migration manufacturer
  - strangler fig ERP replacement
lastmod: 2026-12-13T12:00:00.000Z
mermaid: true
sidebar:
  nav: toolkit
---

Moving a manufacturer's Enterprise Resource Planning (ERP) system to the cloud rarely moves the plant. The manufacturing execution system (MES), the label printers, the scales, the machine controllers and often an older ERP stay on-site for years, for good reasons. The architecture question is not "cloud or on-premises." It is how the two halves talk, and what happens to production on the day the internet connection drops.

This paper is for the owner, operations lead or controller at a manufacturer or distributor planning that move. It covers what should stay on-site, how to connect the two halves, why the plant should send messages rather than make calls, and how to retire the old system one piece at a time without a weekend of crossed fingers.

## Executive summary

- **Design for the link to fail.** The plant must keep producing when the internet is down, and catch up cleanly when it returns.
- **Send messages, don't make calls.** A queue between the plant and the ERP absorbs outages and slowdowns, and makes every completion post exactly once.
- **Choose the link by requirement.** An encrypted tunnel over the internet suits most small plants. A private circuit is for when latency, volume or policy demands it, and it is not encrypted by default.
- **Keep the plant network separate.** Plant equipment reaches out to the queue; nothing on the internet reaches in.
- **Retire the old system by route, not by weekend.** Move one flow at a time, run both in parallel, and let the books tie out before you switch.

## What stays on-site, and why

Some systems belong next to the machines:

- **Equipment that needs instant answers.** A label printer or a scale that waits on a round trip to a cloud region will slow the line every time the network hiccups.
- **Vendor-bound systems.** Many MES products, machine controllers and quality systems are certified only for on-site hardware, or come with service contracts that assume it.
- **Work that must continue offline.** If the plant stops when the internet stops, the internet becomes the plant's most critical machine, and the one you control least.

The ERP, by contrast, is a good cloud candidate: its users are spread across offices, it benefits from managed databases and backups, and most of its work tolerates the few tens of milliseconds a cloud region adds.

## The shape of the design

```mermaid
flowchart LR
    subgraph Plant[Plant, on-site]
        MES[MES and shop-floor systems]
        AG[Integration agent]
        OLD[Older ERP, during transition]
    end
    subgraph Cloud[Cloud]
        HUB[Hub network<br/>gateway, firewall, name resolution]
        Q([Message queue])
        ERP[ERP application]
        DB[(ERP database)]
    end
    MES --> AG
    AG -- outbound only, encrypted --> HUB
    HUB --> Q
    Q --> ERP
    ERP --> DB
    OLD -. read-only, until retired .-> HUB
```

The cloud side follows a hub-and-spoke pattern: shared connectivity (the gateway to the plant, a firewall, name resolution) lives once in the hub, and the ERP lives in its own spoke. The plant connects to the hub, never directly to the ERP.

## Choose the link by requirement

| Option | What it is | Fits when |
|---|---|---|
| **Site-to-site virtual private network (VPN)** | An encrypted tunnel over your existing internet connection | Most small and mid-sized plants: modest volume, standard latency, fast to set up |
| **Two VPN tunnels over two providers** | The same, with a second internet provider for failover | The plant cannot tolerate a single provider's outage |
| **Private circuit** (Azure ExpressRoute, Amazon Web Services (AWS) Direct Connect, Google Cloud Interconnect) | A dedicated connection through a carrier, not over the internet | High volume, predictable latency, or a policy that forbids internet transit |

One trap belongs in every proposal review: **a private circuit is private, but it is not encrypted by default.** If a requirement says the traffic must be encrypted, the design needs encryption on top of the circuit, or a VPN. And a private circuit is still one circuit; it needs a backup path too.

## Send messages, don't make calls

The fragile design has the plant system call the ERP directly for every completed work order. When the link is slow, the plant waits. When the link is down, the completion is lost or retried by hand. When the ERP is being upgraded, the plant stops.

The durable design puts a **message queue** in between (Azure Service Bus, Amazon SQS or Google Cloud Pub/Sub). The plant's integration agent drops each event, such as "work order 4471, operation 30, 500 units complete," into the queue and moves on. The ERP reads from the queue at its own pace. Three properties make this safe for inventory and costing:

- **Nothing is lost while either side is down.** The queue holds messages until the ERP takes them.
- **Each event posts exactly once.** Every message carries a business key (work order plus operation). The queue's duplicate detection and the ERP's own check on that key stop a retried message from posting twice.
- **Order is kept where it matters.** Grouping messages by work order means operation 30 never posts before operation 20.

A finance team will recognize the pattern: the queue is a clearing account. Items sit in it until they are posted, its balance should return to zero every day, and an item stuck there for hours is a reconciling item somebody must explain. Messages that cannot be processed go to a dead-letter queue, the equivalent of a suspense account, and someone owns clearing it.

## Keep the plant network separate

Plant equipment often runs software that cannot be patched as quickly as office computers. Keep it on its own network segment, separate from office devices, and let it make **outbound** connections only, to the queue, through the encrypted link. Nothing on the internet should be able to start a connection into the plant. The integration agent gets its own identity with permission to send to one queue and nothing else. The broader security model is in [[Security architecture for small business]], and the United States National Institute of Standards and Technology (NIST) publishes a free guide to securing operational technology, listed in the sources below.

## Retire the old system by route, not by weekend

A big-bang cutover moves every flow on one weekend and hopes. The alternative is to retire the old ERP one route at a time: receiving first, say, then production reporting, then shipping and invoicing. Each route moves to the new system, runs in parallel with the old one for a period, and switches only when the numbers agree.

The proof is a reconciliation, not a feeling. For each route, compare the two systems' results for the same period: inventory quantities, work-in-progress (WIP) values, the trial balance. When they tie out, switch that route and move to the next. When they do not, the difference tells you what the old system was doing that nobody wrote down. The method is covered in [[Reviving a legacy system without losing what it knows]], and two related examples of our work are [[From Mfg/Pro to QAD Enterprise Edition without losing data]] and [[Getting shop-floor data into the ERP without paper]].

## How it plays out

| Phase | Typical duration | Outcome |
|---|---|---|
| Map the flows | 2–4 weeks | Every message between the plant and the ERP, its volume, and what happens if it is late |
| Build the link and the queue | 2–6 weeks | Encrypted connection with failover, the queue, the integration agent and its identity |
| Move routes one at a time | 1–3 months per route group | Each route in parallel, reconciled, then switched |
| Retire the old system | After the last route | Old ERP set to read-only for the records period, then decommissioned |

## Watch-outs

- **Chatty integrations across the link.** A plant system that makes hundreds of small calls per transaction will be slow over any wide-area network. Batch or queue them.
- **The link as a single point of failure.** One internet provider, one firewall and one tunnel means one cut cable stops posting. Price a second path against the cost of downtime.
- **Name resolution.** Plant systems need to find cloud services by name. Plan how the plant's Domain Name System (DNS) servers will resolve private cloud addresses before go-live, not during it.
- **Switching a route before it ties out.** A difference you have not explained is a difference you will meet again at year-end.

## Questions to ask before you approve the design

- Which plant systems stay on-site, and what happens to production if the internet is down for a shift?
- What happens to a work-order completion that is sent twice, or arrives late?
- Is traffic between the plant and the cloud encrypted, and is there a second path?
- Can anything on the internet open a connection into the plant network?
- For each route moved off the old ERP, what reconciliation proved it was ready?

## Sources

- Microsoft, [Hub-spoke network topology in Azure](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke) — the reference architecture.
- Microsoft, [Azure Service Bus message sessions](https://learn.microsoft.com/azure/service-bus-messaging/message-sessions) — ordered processing per key.
- Microsoft, [Azure Service Bus duplicate detection](https://learn.microsoft.com/azure/service-bus-messaging/duplicate-detection) — exactly-once posting by message identifier.
- NIST, [Guide to Operational Technology (OT) Security, SP 800-82 Rev. 3](https://csrc.nist.gov/pubs/sp/800/82/r3/final) — securing plant systems.

## Next in the series

The final paper, [[How to review a cloud architecture proposal]], turns the questions from this series into a method for judging any design you are handed.

## Start with the flows

If your plant and your ERP still talk through exports, re-keying or a nightly file nobody wants to touch, start by listing the flows and what each one costs when it is late. Our [[ERP consulting]] work covers implementation and integration for manufacturers, and the integration patterns are in [[Making your software talk to each other]]. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
