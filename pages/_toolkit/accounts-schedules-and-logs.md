---
title: "Accounts, schedules and logs as controls"
sub-title: "Part 4 of 5 in Linux skills for the business that runs on it"
description: "Treat Linux accounts, scheduled jobs and logs as business controls, with an access review, a job register and a log test you can run every quarter"
excerpt: "Who has access, what runs unattended and where the evidence goes: three registers that turn server administration into controls you can test."
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: linux
topic_label: "Linux skills"
level: intermediate
order: 40
permalink: /tools/business/accounts-schedules-and-logs/
tags: [linux, access-review, scheduled-jobs, logging, small-business]
keywords:
  - Linux user access review
  - offboarding checklist servers
  - scheduled job register
  - log retention small business
  - IT general controls Linux
lastmod: 2026-12-25T12:00:00.000Z
mermaid: false
sidebar:
  nav: toolkit
---

Three questions decide whether a server can be trusted with financial work. Who can sign in? What runs when nobody is watching? And if something goes wrong, where is the evidence? An auditor calls the answers IT general controls. An administrator calls them Tuesday.

This part covers administrative tasks and essential services, two LPIC-1 topics that together make up 24 of the certification's 120 questions, and the short topic on desktops and accessibility.

## The short version

- **Three registers:** accounts, scheduled jobs and logs. Each has an owner and a review date.
- **Locking a password is not offboarding.** Other ways in stay open until someone closes them.
- **A job that did not run leaves no error.** Only a register tells you it is missing.
- **A log is evidence only if its clock is right** and someone other than the subject can read it.

## The account register

List every account that can sign in, with a person's name beside each one. Then compare it with payroll. The mismatches are your findings.

| Event | What people often do | What closes the account |
|---|---|---|
| Someone leaves | Lock the password | Lock it, expire the account and remove its keys |
| A contractor starts | Create a normal account | Create it with an end date |
| A program needs access | Reuse a person's account | Create a system account that cannot sign in |
| A person changes role | Add the new group | Add the new group and remove the old one |

The first row matters most. On Linux, locking a password stops sign-in with that password. A key that the person installed earlier can continue to work. `chage -E` sets an end date for the account itself, which covers both.

Look for one more thing while you are there: **accounts that share the administrator's number.** Linux recognizes its administrator by the number 0, not by the name, so a second account with that number has full control under another name. In a practice exercise, the usual lookup returned only the first of two. [How to list them all](https://lifehacker.dev/hacks/find-every-uid-0-account/) takes one line.

## The job register

Scheduled jobs live in at least three places: cron, `at` and systemd timers. Few people check all three. Write down each job that the business would miss:

| Field | Example |
|---|---|
| What it does | Copies the bank file to the accounting share |
| When, and in which time zone | Weekdays at 06:30, UTC |
| Which account runs it | `svc-bankfile`, never a person |
| What a good run leaves behind | A dated file and one line in the log |
| Who notices if it does not run | The controller, by 08:00 |

The last field is the one that is usually empty. A failed job leaves an error. **A job that never started leaves nothing.** The control is a check for the expected file, not a hope that someone reads the absence of a message.

Access to the scheduler is itself a permission. One small file, `/etc/cron.allow`, can name everyone who may use cron. We saw a correct list lock out the very person on it, because the file had been created with permissions so strict that the scheduler could not read it. [The whole story](https://lifehacker.dev/hacks/umask-follows-you-through-sudo/) makes a good case for testing a control after you put it in place.

![Terminal: a user is added to the list of people who may schedule jobs and is refused, because the file's permissions keep the scheduler from reading it. After the permissions are corrected, the user is accepted](/assets/images/toolkit/lpic-1-access-list.webp)

*The control as it was first put in place, the refusal, and the correction. Only the file's permissions changed, not its content. Recorded in [CHUI](https://bash-365.github.io/bashos/chui/), the terminal environment of bashOS.*

## Logs you can rely on

Four properties turn a log into evidence:

1. **The clock is right.** Servers should take their time from a common source. When two clocks disagree by five minutes, nobody can put the events of an incident in order.
2. **It lasts long enough.** Rotation deletes old logs by design. Compare the setting with your retention policy; a common default of four weekly files covers one month, not one quarter.
3. **It survives a restart.** The system journal can be kept in memory only. Check that it is stored on disk, with a size limit.
4. **It lives somewhere else too.** An administrator can edit the logs on a server they administer. A copy on another system settles the question.

Test it the way you would test any control. Have someone write a marked message, `logger -p local3.info "Q1 log test"`, and ask for it back a week later, from the copy.

## Remote desktops and accessibility

The certification gives four questions to graphical desktops. Two points carry over to a small business. First, remote access to a screen should run through an encrypted, per-person sign-in, never through a setting that admits a whole machine. Second, accessibility features such as sticky keys, screen readers and high contrast are already in the operating system. Someone on the team should know where they are before a colleague has to ask. The practice lab for this topic sets up a display on a machine that has none, which is [as odd as it sounds](https://lifehacker.dev/tools/bashos-lpic-1-honest-review/).

## The quarterly review

| Step | Evidence to keep |
|---|---|
| Compare accounts with payroll and contractor lists | The signed list, with each removal and its date |
| List members of the administrator groups | The list, with a reason for each name |
| Compare the job register with what is scheduled | The differences, explained |
| Ask for last quarter's marked log message | The message, retrieved from the copy |

For cloud and email accounts, use the same review alongside [[The security baseline every small business needs]].

## Practice before production

| Skill | Practice lab |
|---|---|
| Create, lock, expire and remove accounts | 107.1 |
| Schedule a job three ways, and restrict who may | 107.2 |
| Keep a clock right | 108.1 |
| Route, rotate and find a log message | 108.2 |

They are part of the free [LPIC-1 practice course](https://bash-365.github.io/bashos/lpic-1/labs/), with notes on [administrative tasks](https://bash-365.github.io/bashos/lpic-1/107-administrative-tasks/), [essential services](https://bash-365.github.io/bashos/lpic-1/108-essential-services/) and [desktops](https://bash-365.github.io/bashos/lpic-1/106-user-interfaces-and-desktops/). As a story, they are chapters six to eight of [The Paladin's Oath](https://it-journey.dev/quests/codex/paladins-oath/).

## Watch-outs

- **Shared accounts.** If two people use one, the log cannot say who.
- **Deleting an account the same day.** Its files remain, owned by a number that the next account may receive. Lock it, move the files, then delete it.
- **Jobs under a person's name.** They stop when that person leaves.

## Next in the series

Part 5, [[Network and host checks you can repeat]], looks at the same servers from the outside: which doors are open, and who has tried the handle.

## Start with one register

If you can only do one this month, do the accounts. Our [[Managed IT services]] work can take on the review with you. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
