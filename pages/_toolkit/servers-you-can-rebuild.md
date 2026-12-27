---
title: "Servers you can rebuild on purpose"
sub-title: "Part 2 of 5 in Linux skills for the business that runs on it"
description: "Make a Linux server reproducible: know what boots, what is installed and what mounts, then prove it with a rebuild test your team can run this quarter"
excerpt: "A server nobody can recreate is an asset you do not control. Five records and one rebuild test turn it back into one you do."
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: linux
topic_label: "Linux skills"
level: intermediate
order: 20
permalink: /tools/business/servers-you-can-rebuild/
tags: [linux, servers, disaster-recovery, documentation, small-business]
keywords:
  - Linux server documentation
  - server rebuild test
  - Linux package verification
  - fstab boot failure
  - small business server recovery
lastmod: 2026-12-25T12:00:00.000Z
mermaid: false
sidebar:
  nav: toolkit
---

Most small businesses own one server that works, that everybody uses, and that nobody could recreate. It was set up by someone who has since left. A backup protects its files. It does not protect the knowledge of how the machine was put together, and on the day the hardware fails, that knowledge is what takes the time.

This part covers three topics of the LPIC-1 certification, a vendor-neutral credential for Linux administrators: system architecture, installation and packages, and disks and filesystems. In business terms they answer one question: could we build this again, on purpose, from what is written down?

## The short version

- **Five records describe a server:** what it boots, what is installed, what was changed, what mounts where, and who it is.
- **Each record comes from one command,** so it can be collected monthly and compared with last month's.
- **One wrong line can stop a boot.** Check storage changes before the restart, not after it.
- **The proof is a rebuild.** Until someone has done it once, your recovery time is a guess.

## Five records, five commands

Treat these like an asset register. The register is not the server, but without it you cannot tell what is missing.

| Record | Question it answers | Command |
|---|---|---|
| Boot target and failed services | Did everything that should start, start? | `systemctl get-default`, `systemctl --failed` |
| Installed packages | What would we have to install? | `dpkg -l` or `rpm -qa` |
| Altered files | What differs from what the vendor shipped? | `dpkg -V` or `rpm -Va` |
| Storage | What is mounted where, and from which disk? | `lsblk -f`, `/etc/fstab` |
| Identity | Which name and keys make this machine itself? | `hostnamectl`, `/etc/ssh/ssh_host_*` |

The third row is the one people do not expect. Package managers keep a checksum of every file they install, so they can tie out the server against the vendor's version the way you tie out a subledger. In a practice environment, the check found one altered file in one line:

```text
$ dpkg -V bc
??5??????   /usr/share/man/man1/bc.1.gz
```

The `5` says that the checksum no longer matches. A changed manual page is harmless. A changed program that nobody can explain is a finding.

## The line that stops the server

Linux reads a small table, `/etc/fstab`, to decide which disks to attach at startup. If it names a disk that is no longer there, a common setup is to wait, and then stop and ask for an administrator at the console.

We tested it on a practice machine running Debian 13. With one wrong disk identifier in the table, the machine waited the default 90 seconds and then stopped in emergency mode, with no remote access. With the option `nofail` and a five-second limit on the same wrong line, it started normally in about eight seconds and recorded the failure in its log. The [step-by-step account](https://lifehacker.dev/hacks/fstab-typo-nofail-findmnt-verify/) includes the way back in.

![Console of a practice server that stopped during startup: a disk timed out, three items that depend on it failed, and the server reports emergency mode and asks for the root password](/assets/images/toolkit/lpic-1-emergency-mode.webp)

*The practice server after a restart with one wrong line. This prompt appears only on the console, so nobody who connects over the network will see it. Routine kernel messages are turned down to keep it readable.*

![Terminal on the same server with the option nofail: startup finished in seconds, the system reports running, and the search for the missing disk's folder returns nothing](/assets/images/toolkit/lpic-1-nofail-start.webp)

*The same wrong line with `nofail`: the server reports `running`, and the red mark at the end is the only sign that the disk is absent. Somebody still has to look.*

The lesson for whoever approves changes:

- **Run the check first.** `findmnt --verify` reported the bad line before any restart.
- **Decide per disk.** A data disk that the business cannot work without should stop the startup. An archive disk should not.
- **Know who can reach the console.** For a cloud server that is a setting in the provider's portal. For the one in the closet it is a keyboard, a screen and a person.

## Clones share an identity

Copying a working virtual machine is a quick way to get a second one, and it copies the machine's identity as well: its internal ID and the keys other systems use to recognize it. Two servers that present the same keys cannot be told apart, which weakens the warning people rely on when they connect. Give each copy its own name, machine ID and host keys as part of the checklist, before it goes into service.

## The rebuild test

Once a year, and after any large change, build the server again next to the original:

1. **Start from the records** and a clean installation. Nothing may be copied from the old server except data from the backup.
2. **Write down every question** that the records did not answer. Those are the gaps.
3. **Restore the data** and have a user of the system confirm that it is right.
4. **Record the hours.** That number is your real recovery time objective (RTO), the time you need to be running again.
5. **Update the records,** then delete the copy.

Expect step 2 to take the longest the first time. Compare the hours with the price of an unplanned outage in [[Pricing downtime: what resilience is worth]], and pair it with [[Backups and recovery that actually work]].

## Practice before production

Whoever does this work can rehearse each piece on machines that do not matter:

| Skill | Practice lab |
|---|---|
| Find a service that failed at boot | 101.2 |
| Verify packages on Debian and Red Hat systems | 102.4, 102.5 |
| Give a cloned machine its own identity | 102.6 |
| Repair a damaged filesystem | 104.2 |
| Write and test `/etc/fstab` | 104.3 |

They belong to the free [LPIC-1 practice course](https://bash-365.github.io/bashos/lpic-1/labs/), with notes on [system architecture](https://bash-365.github.io/bashos/lpic-1/101-system-architecture/), [installation and packages](https://bash-365.github.io/bashos/lpic-1/102-installation-and-packages/) and [devices and filesystems](https://bash-365.github.io/bashos/lpic-1/104-devices-and-filesystems/). The same ground is covered as a story in the first, second and fourth chapters of [The Paladin's Oath](https://it-journey.dev/quests/codex/paladins-oath/).

## Watch-outs

- **A snapshot is not a record.** It restores the machine, along with whatever nobody understood about it.
- **Notes that live on the server.** Keep the records somewhere that survives it.
- **Changes made at the console at night.** They are often right and rarely written down. Compare the altered-files list each month.

## Next in the series

Part 3, [[Scripts your auditor can read]], covers the commands and scripts that run on these servers, and how to tell a result from a guess.

## Find out before the hardware does

If you have a server that nobody could rebuild today, start with the five commands. Our [[Managed IT services]] work includes documenting and testing systems like it. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
