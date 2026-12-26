---
title: "Network and host checks you can repeat"
sub-title: "Part 5 of 5 in Linux skills for the business that runs on it"
description: "A repeatable way to diagnose a network fault and audit a Linux server for open ports, spare administrators and unused services, with a one-page record"
excerpt: "Six questions find most network faults, and six checks find most forgotten doors. Write down the answers and you can compare them next quarter."
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: linux
topic_label: "Linux skills"
level: advanced
order: 50
permalink: /tools/business/network-and-host-checks/
tags: [linux, network, security, audit, small-business]
keywords:
  - Linux server security checklist
  - network troubleshooting steps
  - open port audit
  - quarterly server review
  - SSH hardening small business
lastmod: 2026-12-25T12:00:00.000Z
mermaid: false
sidebar:
  nav: toolkit
---

Two conversations go badly in small companies. One starts with "the internet is down", and ends an hour later with somebody restarting everything. The other starts with a customer's security questionnaire, and ends with somebody guessing. Both improve with the same habit: ask a fixed list of questions in a fixed order, and write down the answers.

This last part covers LPIC-1's networking and security topics, 24 of the certification's 120 questions. The commands are for whoever looks after your servers. The two lists and the one-page record are for whoever answers for them.

## The short version

- **Diagnose from the bottom up.** Six questions, each with one command, find the layer that failed.
- **Audit from the inside.** Six checks show the doors that a server holds open.
- **A closed door needs a second look.** Some services start again by themselves.
- **The record is the control.** This quarter's answers matter most beside last quarter's.

## Six questions for a network fault

| Order | Question | Command | If the answer is no |
|---|---|---|---|
| 1 | Is the connection up? | `ip link` | Cable, port or virtual switch |
| 2 | Does the machine have an address? | `ip address` | Address assignment |
| 3 | Which way would traffic go? | `ip route get ADDRESS` | A missing or wrong route |
| 4 | Does the other side answer? | `ping` | A firewall, or the other machine |
| 5 | Is the name right? | `getent hosts NAME` | Name lookup (DNS) or a local file |
| 6 | Is the service listening? | `ss -tlnp` | The application |

In a practice exercise, one machine could not reach another, and the only message was `connect: Invalid argument`. The name was right and the connection was up. Question 3 showed the cause: a leftover rule that discarded traffic to that single address. Restarting the application, the usual first move, would have changed nothing.

![Terminal: a connection test fails with Invalid argument, the name resolves to an address, and the routing table ends with a blackhole rule for that same address](/assets/images/toolkit/lpic-1-network-fault.webp)

*The fault, question by question. The last line of the routing table discards traffic to the address that the name returned. Recorded in [CHUI](https://bash-365.github.io/bashos/chui/), the terminal environment of bashOS.*

The order is worth more than the commands. It means that two people looking at the same fault will find the same answer, and that a ticket can say *questions 1 to 3 pass, 4 fails* instead of *still broken*.

## Six checks for a server

| Check | What you want to see | Why it matters |
|---|---|---|
| Open ports | A short list, each with an owner | Every open port is a program that strangers can talk to |
| Accounts with number 0 | One: `root` | A second one is a second administrator |
| Accounts without a password | None | Some services will accept them |
| Who may act as administrator | Named people, limited commands | Broad rights outlive their reason |
| Programs that run with administrator rights | Only those the vendor shipped | A forgotten one can hand over the machine |
| How people connect | Personal keys, one per person | A shared password cannot be withdrawn from one person |

The fifth check deserves a word. A Linux program can be marked to run with its owner's rights, whoever starts it. Several standard tools need this. A leftover from an old installation does not, and in the practice audit one such program gave an ordinary user administrator rights for as long as it ran.

![Terminal: a search finds one program outside the vendor's folders, its listing is highlighted in red, and running it as an ordinary user reports effective administrator rights](/assets/images/toolkit/lpic-1-borrowed-rights.webp)

*The fifth check in practice. One leftover program is found, and an ordinary user who starts it acts with administrator rights: `euid=0(root)`.*

> Run port scanners only against systems you own or have written permission to test. That applies to your provider's network too.

## Closing a door properly

Turning off a service is not always enough. On current Linux systems a *socket* can listen on the service's behalf and start it at the next connection. In the practice audit, the process holding the port was the system manager itself, not the old service, which is how you recognize the arrangement.

So finish every closure with the same three steps:

1. **Disable what listens,** the socket and the service.
2. **Look at the port list again,** from the server and from another machine.
3. **Look once more after the next restart.** A change that lasts until then is a pause.

## The one-page record

| Item | Last quarter | This quarter | Explained by |
|---|---|---|---|
| Open ports | | | |
| Accounts with number 0 | | | |
| Accounts without a password | | | |
| People with administrator rights | | | |
| Programs with administrator rights | | | |
| Pending security updates | | | |

Differences are the review. A port that appeared without a change request is a question for this week. The page also answers a large part of a customer's questionnaire, with a date on it. For the update row, see [[Hold the major: a software update policy you can sign off on]].

## Practice before production

| Skill | Practice lab |
|---|---|
| Find a fault layer by layer | 109.3 |
| Give a server a fixed address | 109.2 |
| Audit a server for rights and ports | 110.1 |
| Remove a second administrator and an old service | 110.2 |
| Connect with keys, and sign a file | 110.3 |

They belong to the free [LPIC-1 practice course](https://bash-365.github.io/bashos/lpic-1/labs/), with notes on [networking](https://bash-365.github.io/bashos/lpic-1/109-networking-fundamentals/) and [security](https://bash-365.github.io/bashos/lpic-1/110-security/). The story version is the last two chapters of [The Paladin's Oath](https://it-journey.dev/quests/codex/paladins-oath/). Older guides use tools such as `ifconfig` and `netstat`, and many servers no longer have them; here is [what replaced each one](https://lifehacker.dev/hacks/linux-exam-commands-that-left-your-server/).

## Watch-outs

- **Checking only from inside.** A firewall can hide a port or expose one. Look from both sides.
- **Changing the remote connection remotely.** Keep a second session open until the new one works.
- **An audit with no findings.** Make sure that it could have found one: open a test port, and see whether the list shows it.

## The series

1. [[What LPIC-1 proves, and what it does not]]
2. [[Servers you can rebuild on purpose]]
3. [[Scripts your auditor can read]]
4. [[Accounts, schedules and logs as controls]]
5. Network and host checks you can repeat (this page)

## Fill in the first column

The first record takes the longest, because every line needs an explanation. Our [[Managed IT services]] work includes this review and the fixes that follow from it. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
