---
title: "Scripts your auditor can read"
sub-title: "Part 3 of 5 in Linux skills for the business that runs on it"
description: "What makes a Linux script safe to rely on for reports and month-end work: checked input, honest exit status, evidence you can rerun, and a second reader"
excerpt: "A script is a control if it refuses bad input, reports failure and leaves evidence. Four tests show whether yours does."
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: linux
topic_label: "Linux skills"
level: intermediate
order: 30
permalink: /tools/business/scripts-your-auditor-can-read/
tags: [linux, automation, bash, audit-trail, small-business]
keywords:
  - bash script audit trail
  - automating reports with Linux
  - shell script review checklist
  - month-end automation controls
  - command line data analysis for finance
lastmod: 2026-12-25T12:00:00.000Z
mermaid: false
sidebar:
  nav: toolkit
---

Somewhere in your business a script moves a file every night, and a report depends on it. It is probably ten lines long. If it fails loudly, you lose an hour. If it fails silently, you close the month on last week's numbers.

If you build the close workbook, you already know how to judge a script. A pipeline of commands is a chain of helper columns, an exit status is a check cell, and a quoted variable is an absolute reference: the detail that keeps a formula right when someone copies it. This part covers two LPIC-1 topics, the command line and shell scripting, which together make up 34 of the certification's 120 questions.

## The short version

- **A wrong question returns a confident answer.** Check a sample of rows, not only the total.
- **A script is a control when it refuses bad input, reports failure and leaves evidence.**
- **Four short tests** will tell you which of your scripts qualify.
- **A second reader is a reviewer.** Treat a change to a script like a change to a journal entry.

## Two counts that look alike

Suppose you ask who appears most often in a log of web requests. The command `uniq -c` counts repeats, but only when equal lines sit next to each other. We ran the question both ways on the same practice file:

| | Without sorting first | With sorting first |
|---|---|---|
| First | 4 (192.0.2.10) | 101 (192.0.2.10) |
| Second | 3 (192.0.2.13) | 78 (192.0.2.11) |
| Third | 3 (192.0.2.13) | 59 (192.0.2.15) |

![Terminal showing the same count twice: without sorting, 4, 3 and 3 with one address repeated, and with sorting, 101, 78 and 59](/assets/images/toolkit/lpic-1-two-tallies.webp)

*Both runs, as they happened. The commands differ by one word, and neither one reports a problem. Recorded in [CHUI](https://bash-365.github.io/bashos/chui/), the terminal environment of bashOS.*

Neither run printed an error. The left column is wrong by a factor of 25, and its second and third rows are the same address, which is the only clue. A reviewer who ties the total back to the number of lines in the file catches it at once. [More on that trap](https://lifehacker.dev/hacks/sort-uniq-count-tally/).

A quieter version: in one practice exercise, two different searches both returned the count 2, and they had matched different lines. **The total tied and the detail did not.** Ask to see the rows.

![Terminal showing two searches: the first matches lines 4 and 6, the second lines 3 and 4, with the matched text in red, and both counts are 2](/assets/images/toolkit/lpic-1-same-count-different-lines.webp)

*The highlighting shows what each search matched: lines 4 and 6 above, lines 3 and 4 below, and a total of 2 for both.*

## What a dependable script does

| Property | In accounting terms | In the script |
|---|---|---|
| Refuses bad input | A form that will not post without an account | Checks its arguments, and stops with a message |
| Reports failure | A reconciliation that shows its difference | Ends with an exit status other than 0 |
| Handles odd names | A lookup that survives a trailing space | Puts quotes around every variable |
| Leaves evidence | A tick mark with initials and a date | Writes what it did, and when, to a log |
| Can be run twice | A reversing entry that cannot post twice | Checks whether the work is already done |

The exit status deserves a sentence of its own. Every Linux program ends with a number: 0 means success, anything else means failure. Schedulers and other scripts act on that number, not on the text on the screen. A script that prints "ERROR" and ends with 0 has told the scheduler that everything is fine.

Here is the first property in five lines, from the course's own model answer:

```bash
if [ $# -ne 1 ] || ! [[ $1 =~ ^[0-9]+$ ]]; then
  echo "Usage: countdown N" >&2
  exit 2
fi
```

## Four tests you can ask for

None of these needs you to read the code. Ask whoever maintains the script to run them in front of you, on a copy:

1. **Run it with nothing.** No file, no argument. It should explain itself and fail.
2. **Run it on a file with a space in its name.** `March close.csv` finds the missing quotes.
3. **Take away the source.** Rename the input folder. The script should fail, and somebody should hear about it.
4. **Run it twice.** The second run should not double anything.

Then ask the scheduler what it recorded. If tests 1 and 3 look like successes there, that is the first thing to fix. The [strict-mode header](https://lifehacker.dev/hacks/bash-strict-mode-fail-loudly/) many teams start with is one line, with limits worth knowing.

## Keep the evidence

A script that supports a financial report belongs under the same rules as the report:

- **Version history.** Keep it in a repository, so that every change has an author, a date and a reason. [[Version control for month-end CSV exports]] uses the same idea for data.
- **Maker and checker.** One person changes it, another reads it. A free tool, ShellCheck, reads first and finds common mistakes.
- **A saved input.** Keep the source file with the result, with its checksum, so that the run can be repeated.

## Practice before production

| Skill | Practice lab |
|---|---|
| Answer questions from a log with filters | 103.2 |
| Search with patterns, and know what matched | 103.7 |
| Separate results from error messages | 103.4 |
| Write two scripts that check their input | 105.2 |

The labs check the result automatically. They are part of the free [LPIC-1 practice course](https://bash-365.github.io/bashos/lpic-1/labs/), with notes on [commands](https://bash-365.github.io/bashos/lpic-1/103-gnu-and-unix-commands/) and [shells and scripting](https://bash-365.github.io/bashos/lpic-1/105-shells-and-scripting/). [The Paladin's Oath](https://it-journey.dev/quests/codex/paladins-oath/) teaches the same topics as a story, in its third and fifth chapters.

## Watch-outs

- **The script only one person can read.** Ten clear lines beat three clever ones.
- **Passwords inside scripts.** They end up in backups, in version history and on screens. Use a secrets store.
- **Success by email only.** A message that stops coming is easy to miss. Alert on absence.

## Next in the series

Part 4, [[Accounts, schedules and logs as controls]], covers who may run these scripts, when they run and where the evidence goes.

## Bring one script

If a report you sign depends on a script you have never seen tested, that is a good place to start. Our [[Managed IT services]] work covers the systems around it. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
