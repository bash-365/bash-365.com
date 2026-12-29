---
title: "DR: IT’s Kind of Doctor"
sub-title: "When the recovery plan is a prompt, the system that wakes up may only be a cousin of the one that went down"
description: "When prompts become the provisioning stack, disaster recovery stops being a restore and becomes a reconciliation you can prove without asking a model"
author: "Amr Abdel-Motaleb"
layout: article
date: 2026-12-22T12:00:00.000Z
lastmod: 2026-12-23T12:00:00.000Z
draft: false
categories: [muses, ai]
tags: [ai, agentic-ai, disaster-recovery, audit-trail, governed-ai, security, denver-smb]
keywords: [agentic disaster recovery, AI disaster recovery for small business, recovery point objective RPO, recovery time objective RTO, AI audit trail, deterministic recovery, Denver IT consultant]
preview: /images/previews/dr-its-kind-of-doctor.png
excerpt: "A practiced restore brings the same machine back. An agent rebuilt from a prompt brings back something that sounds like the old system and fails in new places. Recovery has to stay a reconciliation."
---

## The restore that used to be boring

Disaster recovery (DR) in ordinary infrastructure is a cold discipline, and that is its virtue. You name two numbers: the recovery point objective (RPO), how much data you can afford to lose, and the recovery time objective (RTO), how long you can afford to be dark. Then you practice until the drill is dull. If a region fails, you restore the last good state, replay the write-ahead log, rehydrate the volumes, and apply the same infrastructure-as-code that built the estate the first time. Bit for bit, the patient is supposed to wake up as the same person who went under.

That contract is what a controller would recognize as a tie-out. The books either match the source documents or they don't. A restore either matches the last committed state or it doesn't. Nobody asks the backup software to remember, in its own words, what Tuesday felt like. The [National Institute of Standards and Technology's contingency planning guide](https://csrc.nist.gov/pubs/sp/800/34/r1/final) treats recovery as a planned return to a known operating state, not as an improvisation. [[Backups and recovery that actually work]] is the small-business version of the same idea: a backup you have never restored is a hope, not a control. [[Pricing downtime: what resilience is worth]] is the finance half: the next nine of availability is only worth buying if the downtime it avoids costs more than the control.

Agentic systems break the contract, quietly, and usually after someone has already called the prompt library "the platform." The agents are artificial intelligence (AI) with a login and a budget. The recovery plan still assumes the servers were the system.

## What breaks when the prompt becomes the stack

A small or medium business (SMB) doesn't usually set out to make a chatbot the provisioning layer. It happens the way shadow information technology (IT) happens. Someone wires an agent to open tickets, draft configs, rotate a workflow, or stand up a repo from a skill file. The configuration files and the tool schemas get committed, because those look like code. The thing that actually ran the operation doesn't. That thing was a trajectory: the corrections a person typed at 11 p.m., the edge case a harness learned to route around, the phrasing that happened to land on one model checkpoint and not the next.

When that stack fails, the old DR question is the wrong one. "Can we bring the servers back?" assumes the servers were the system. The new question is closer to a close: can we prove the operation that wakes up is still ours?

Run the same Ansible playbook twice and you get the same machine. Run the same prompt twice, especially after a model deprecation, a silent weight update, or a wiped context store, and you get a plausible cousin. It uses the same cadence. It cites the same rules. It fails in places the original never failed. You didn't restore the system. You hired an understudy who read a summary of the script.

The fracture gets worse when the data underneath disappears. A curated training set, a fine-tuning corpus, or a year of human-labeled evaluations is not a cache. If it vanishes, asking a model to regenerate it from first principles is a photocopy of a photocopy. The missing nuance gets smoothed toward the model's priors. What comes back is a polished caricature of what the company used to know. Synthetic reconstruction is useful for discovery. It is a poor substitute for a ledger. The same collapse shows up when a model is trained on its own output: the rare cases disappear first, and the average gets more confident.

This is the same split [[The deterministic-first doctrine]] already draws for ordinary automation: if a step can be a script, it is a script, and the model stays off the critical path of any fact. Recovery is the moment that doctrine stops being taste and becomes survival.

## Draw the line before the outage

Surviving an incident with agents in the stack means deciding, in daylight, what is allowed to be probabilistic and what must remain deterministic.

Generation is for discovery, synthesis, and adaptation. Recovery is for reconciliation. No accountant is asked to invent a missing ledger from memory. The firm keeps an immutable audit trail so nobody has to guess what was true yesterday. Agentic resiliency has to borrow that discipline, the same way [[IT is the new finance department]] argues that IT already runs finance's controls under other names. [[The AI audit trail: log prompts like journal entries]] is the close cousin: if a model touched a financial workflow, the action needs who, what, when, source, and approval.

The boundary, written so a builder and a controller can both use it:

| Allowed to be probabilistic | Must remain deterministic |
|---|---|
| Drafting a change, exploring a design, proposing a migration | The compiled artifact that actually shipped: schema, config, signed output |
| Suggesting a recovery step | The decision that the step ran, who approved it, and what it changed |
| Ranking likely causes during an incident | The golden dataset, failure transcripts, and eval suite that define "still ours" |
| Summarizing a long chat for a human | The write-ahead record of memory, overrides, and operating decisions |

Four rules follow from that table.

**Prompts and harnesses are compilers, not sources of truth.** What they produce (schemas, migrations, verified configs, pinned artifacts, signed outputs) must be committed, versioned, and restorable without invoking a single token. If the only copy of a production behavior lives inside a prompt, you do not have a source of truth. You have a recipe that depends on a kitchen you do not control.

**Guardrails are only real if their tests survive.** Keeping the system prompt does not recover an agent's behavior. Keeping the golden dataset, the failure transcripts, and the eval suite does. Those tests are the reconciliation: they prove a rebuilt agent still refuses the same mistakes. A guardrail with no surviving test is a slogan.

**Context needs a write-ahead log.** Memory, decisions, and overrides cannot live only in opaque embeddings or a vendor's chat history. If a decision changed how the system operates, it belongs in a plain, human-readable record with provenance. A write-ahead log (WAL) in a database exists so a crash can replay committed work; [PostgreSQL's documentation](https://www.postgresql.org/docs/current/wal-intro.html) is the textbook statement of that idea. Agent memory needs the same shape, in a form a person can read without asking the model what it meant.

**Datasets are crown jewels, not caches.** If you cannot deterministically re-derive a dataset from raw, durable sources, it is not regenerable. It needs cold, immutable, offline backups, the same 3-2-1 habit [[Backups and recovery that actually work]] already asks of ordinary files. A dataset you would not trust a model to invent is a dataset you cannot afford to keep only in the model's neighborhood.

## What reconciliation-grade recovery looks like on a Tuesday

The practice version is smaller than a platform rewrite, and stricter than a backup job.

Start with an inventory a finance person would accept. List every agent, harness, prompt pack, skill, memory store, eval suite, and dataset that can change production. For each one, write down where the compiled output lives, where the tests live, and whether a restore can happen with the model turned off. If the answer is no, that row is not recoverable. It is only re-enactable.

Then run a drill that does not flatter the model. Restore the artifacts. Replay the write-ahead record. Re-run the eval suite. Compare the refusals, the schemas, and the signed outputs to the last known good close. If the rebuilt agent "sounds right" and the evals fail, the drill failed. Sounding right is how cousins get hired.

Watch three failures, because they show up after the demo works:

- The team backs up the prompts and forgets the evals, then cannot tell a restored agent from a talented impersonator.
- The memory store is treated as the record, so a wiped context window deletes decisions nobody wrote down.
- Someone "recovers" a lost evaluation set by asking a model to invent replacements, and the next quarter's quality numbers look better because the hard cases were smoothed away.

None of that requires a new department. It requires the same close IT already owes the rest of the company: look at the systems, restore one thing for real, and sign that the result still ties. A reconciliation either ties or it fails. A regenerated prompt only sounds like it might.

## Next step

The old DR asked whether the servers could come back. Agentic DR asks whether you can prove the mind that wakes up is still yours, without asking it to invent its own past. Let agents improvise the future. Do not let them improvise the recovery. If you are putting agents on a production path and want the recovery boundary drawn against the systems you actually run, the first call is a conversation about those systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us. Our [[AI solutions and intelligent automation]] work sits on that same rule: a person still approves what matters. [Book a free consultation](/contact/).
