---
title: "What LPIC-1 proves, and what it does not"
sub-title: "Part 1 of 5 in Linux skills for the business that runs on it"
description: "How a small business should read the LPIC-1 Linux certification when hiring, training or choosing a provider, and the hands-on test to pair it with"
excerpt: "The certificate says a person knows the subject. A 20-minute exercise says they can do the job. Ask for both, and know what each one costs."
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: linux
topic_label: "Linux skills"
level: foundational
order: 10
permalink: /tools/business/what-lpic-1-proves/
tags: [linux, certification, hiring, training, small-business]
keywords:
  - LPIC-1 certification for employers
  - hiring a Linux administrator
  - Linux skills assessment
  - Linux training for a small team
  - LPIC-1 exam topics
lastmod: 2026-12-25T12:00:00.000Z
mermaid: false
sidebar:
  nav: toolkit
---

Your business probably runs on Linux, whether or not anyone has said so. The web store, the file server in the closet, the cloud machine behind the accounting software and the appliance that does the backups are all likely to be Linux underneath. Somebody has to look after them, and sooner or later you have to judge whether that somebody can.

This guide is for the owner, controller or operations manager who makes that call, and for the information technology (IT) generalist who wants to grow into the role. It explains what one well-known certificate proves, what it leaves open, and how to check the rest in 20 minutes. The four parts that follow take the certificate's topics one at a time and turn each into something you can use this quarter.

## The short version

- **LPIC-1 is a fair signal of breadth.** It covers what a junior administrator needs, on more than one kind of Linux, and it is not tied to a vendor.
- **It does not observe anyone working.** Both exams are question-and-answer. Nobody repairs a machine in front of an examiner.
- **Pair it with a small exercise.** A free practice environment can hand a candidate a broken machine and check the result.
- **Training someone you already trust is often the better buy.** They know your business, and the material is free.

## What the certificate is

LPIC-1 is the first level of the Linux Professional Institute (LPI) certification program. A person earns it by passing two exams, 101 and 102. Each has 60 questions in 90 minutes, multiple choice with some answers typed in. There are no prerequisites, and the certification is valid for five years. [LPI's own page](https://www.lpi.org/our-certifications/lpic-1-overview/) has current prices and languages.

Every objective has a published weight, which is the number of questions about it. That makes the exam unusually easy to read as a job description:

| Topic | Questions | What it means in your business | Read more |
|---|---|---|---|
| 101 System architecture | 8 | Someone can say why a server did not start | [[Servers you can rebuild on purpose]] |
| 102 Installation and packages | 12 | Software is installed and updated in a way you can repeat | [[Servers you can rebuild on purpose]] |
| 103 Command line | 26 | Questions about your data and logs get answered in minutes | [[Scripts your auditor can read]] |
| 104 Disks and filesystems | 14 | Storage is laid out, mounted and permissioned on purpose | [[Servers you can rebuild on purpose]] |
| 105 Shells and scripting | 8 | Repeated work becomes a script with a result you can check | [[Scripts your auditor can read]] |
| 106 Desktops | 4 | Remote access and accessibility are not an afterthought | [[Accounts, schedules and logs as controls]] |
| 107 Administrative tasks | 12 | People who leave lose their access, and jobs run on time | [[Accounts, schedules and logs as controls]] |
| 108 Essential services | 12 | Clocks, logs and mail can be trusted | [[Accounts, schedules and logs as controls]] |
| 109 Networking | 14 | An outage is found by evidence, not by restarting things | [[Network and host checks you can repeat]] |
| 110 Security | 10 | Unused doors are closed, and someone looks for new ones | [[Network and host checks you can repeat]] |

## What it does not tell you

- **Whether the person works carefully.** Knowing the command that formats a disk is not the same as pausing before pressing Enter.
- **Whether they write things down.** The exam cannot see documentation, and your business depends on it.
- **Cloud, containers and automation tools.** Those have their own certificates. LPIC-1 is the layer underneath.
- **Your systems.** No certificate knows why your invoices export at 2 a.m.

There is also a newer reason for caution. An artificial intelligence (AI) model answered [all 120 questions of a mock version of both exams](https://lifehacker.dev/posts/2026/12/25/perfect-score-broken-lab/) correctly, shortly after it had misused the practice environment and caused 12 failures of its own making. Recall is becoming cheap. Judgment on a live system is not.

## The 20-minute exercise

The open source [LPIC-1 practice course](https://bash-365.github.io/bashos/lpic-1/), which our organization publishes as part of bashOS, sets up throwaway Linux machines, breaks something specific and then checks the repair. It is a study tool, and it works as a fair, repeatable work sample too.

1. **Choose one lab that resembles your work.** The [full list](https://bash-365.github.io/bashos/lpic-1/labs/) has 41. Three good first choices: a service that failed at boot (101.2), a network fault between two machines (109.3) and an audit of a host (110.2).
2. **Prepare the machine beforehand.** It needs a Linux computer with Podman. The first start downloads and builds for several minutes; later ones take seconds.
3. **Let the person use the manual.** You want to see how they find out, not what they memorized.
4. **Watch the order of work.** Do they look before they change something? Do they say what they expect to happen?
5. **Ask for three sentences at the end**: what was wrong, how they knew, and how to prevent it.

![A practice lab in a terminal: a task with four numbered jobs about a broken network, and below it a check that lists six results in red as missing](/assets/images/toolkit/lpic-1-work-sample.webp)

*What a candidate sees: the task in plain words, and a check that says what is missing and never how to fix it. Recorded in [CHUI](https://bash-365.github.io/bashos/chui/), the terminal environment of bashOS.*

Score it like any control. A result that passes, a method you could follow and a note someone else can use are three separate checks.

> The labs and their solutions are public. Treat a pass as the start of the conversation, and the explanation as the evidence.

## Hire, train or contract

| Option | Fits when | What to check |
|---|---|---|
| **Hire** a certified administrator | You run enough servers to fill the job | The certificate, the exercise and a writing sample |
| **Train** someone you have | A capable generalist already knows your business | An hour a day of protected time, and a date for each exam |
| **Contract** the work out | You have a handful of servers and no spare hours | Who does the work, what is written down, and what you keep if you leave |

For the middle row, a realistic plan is 40 to 60 hours of study, or six to ten weeks at an hour a day. The course costs nothing beyond that time; the exam fees are LPI's. People who learn better with a story can follow the same ten topics as [a free quest campaign on IT-Journey](https://it-journey.dev/quests/codex/paladins-oath/), with a test of practice as well as knowledge at each half.

## Watch-outs

- **A certificate past its five years** is a sign of what someone once knew. Ask what they have run since.
- **Paying for the exam and not for the hours.** Without protected time, the fee is the only part that gets spent.
- **One person who knows everything.** Two people with half the topics each are safer than one with all of them.

## Next in the series

Part 2, [[Servers you can rebuild on purpose]], starts where most surprises do: with a machine that everyone uses and nobody could recreate.

## Decide with evidence

If you are weighing a hire, a training plan or a provider for the Linux systems you depend on, our [[Managed IT services]] page describes how we approach that work. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)

*BASH Consulting is not affiliated with the Linux Professional Institute. LPI and LPIC are its trademarks.*
