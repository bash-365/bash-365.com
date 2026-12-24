---
title: "Where the general ledger should live"
sub-title: "White paper 2 of 5 in Enterprise architecture for small business"
description: How to choose a cloud database for an ERP or accounting system by the ledger's integrity requirements first, and why more scale is the wrong question
excerpt: The right home for your books is the database that refuses to record a lie. Choose by integrity, then by cost and operations, and never by the demo.
author: "Amr Abdel-Motaleb"
layout: default
categories: [business]
topic: whitepapers
topic_label: "White papers"
level: intermediate
order: 20
permalink: /tools/business/where-the-ledger-lives/
tags: [white-paper, erp, database, general-ledger, azure, small-business]
keywords:
  - choosing a database for ERP
  - general ledger database design
  - Azure SQL vs PostgreSQL
  - NoSQL vs SQL for accounting
  - ACID transactions accounting
  - double-entry database constraints
  - ERP database in the cloud
lastmod: 2026-12-13T12:00:00.000Z
mermaid: true
sidebar:
  nav: toolkit
---

Every cloud platform offers a shelf of databases, and every vendor demo makes its favorite look fast. For an Enterprise Resource Planning (ERP) or accounting system, speed and scale are the wrong first questions. The first question is whether the database refuses to record a lie: an entry that does not balance, a line that posts to an account that does not exist, half a journal entry left behind after a crash.

This paper is for the controller, chief financial officer (CFO) or information technology (IT) lead deciding where a new or migrated ERP's data will live. It translates what the general ledger (GL) needs into what a database must guarantee, compares the realistic options, and shows how to make the choice in a way an auditor, or your successor, can follow.

## Executive summary

- **Choose by the ledger's requirements, not by the feature list.** Integrity comes first; cost, operations and portability rank the candidates that pass.
- **The ledger needs a relational database.** Transactions that post whole or not at all, keys that refuse orphan lines, and constraints that refuse unbalanced entries are relational features.
- **More scale is not a reason.** A globally distributed non-relational (NoSQL) database is a strong fit for catalogs and telemetry. It is the wrong home for double-entry books.
- **Let the database enforce the rules, not only the application.** Integrations, scripts and future systems will write to the same tables.
- **Some protections must be chosen on day one.** Backup geography, private networking and retention are cheaper to set at creation than to retrofit.

## What the ledger requires, in database terms

Finance already has precise requirements. Each one maps to a database property you can test.

| What the ledger needs | Database property | How you test it |
|---|---|---|
| An entry and its lines post together, or not at all | Atomic transactions | Post an entry, fail it halfway, and confirm nothing was saved |
| No line posts to an account that does not exist | Foreign keys | Insert a line with a made-up account and watch it fail |
| Debits equal credits for every entry | Check constraints and a balance check at commit | Commit an unbalanced entry and watch it fail |
| The same invoice cannot post twice | Unique constraints | Post the same document number twice |
| You can show what the books said on any past date | Point-in-time restore and an append-only history | Restore yesterday's state to a new server and compare |
| Auditors can trust that history was not altered | Tamper-evident ledger tables or audit logs | Verify the stored digests or review the change log |

The first four rows are the classic ACID guarantees (atomicity, consistency, isolation and durability) that relational databases were built to provide. They are not optional extras for a ledger. They are the reason the ledger can be trusted.

## The realistic options

The names below are Microsoft Azure's, with the Amazon Web Services (AWS) and Google Cloud equivalents alongside. The pattern is the same on every platform.

| Option | What it is | When it fits |
|---|---|---|
| **Azure SQL Database** (Amazon RDS for SQL Server) | Managed SQL Server engine; Microsoft patches, backs up and runs high availability | An ERP built on SQL Server that needs no instance-level features |
| **Azure SQL Managed Instance** | Near-full SQL Server compatibility, inside your private network | An older ERP that depends on SQL Agent jobs, cross-database queries or similar instance features |
| **SQL Server on a virtual machine** | You run the whole server and its operating system | A vendor that requires full control, or a feature no managed service supports |
| **Azure Database for PostgreSQL** (Amazon RDS or Aurora for PostgreSQL; Google Cloud SQL) | Managed open source relational database | Open source or modern ERPs, and anyone who values running the same engine anywhere |
| **Azure Cosmos DB** (Amazon DynamoDB; Google Firestore) | Globally distributed NoSQL with tunable consistency | Product catalogs, session data and telemetry; not double-entry books |

The managed options cost more per hour than a virtual machine and usually less per year once staff time is counted, because patching, backups and failover become the provider's job instead of yours. A self-managed database server is a reasonable choice only when something forces it.

## Why more scale is the wrong question

Cosmos DB, and globally distributed NoSQL databases like it, replicate across regions and answer reads in milliseconds. In a vendor demo that looks like the safe, modern choice. For a ledger it fails the requirements table above: Cosmos DB offers transactions only within a single logical partition, and it has no foreign keys. An entry that touches many accounts, and the reports that read across all of them, need guarantees it does not give.

A design that picks the biggest service on the shelf for every box looks impressive and is often wrong. The test for every component is the same question: **which requirement forces this?** If none does, choose the simpler option.

## Let the database refuse a lie

Most ERPs check that entries balance in their own code. A careful design also makes the database refuse an unbalanced entry, because the application is not the only writer: integrations, migration scripts, a well-meaning fix at month-end, and next year's new system all write to the same tables. In PostgreSQL, two short declarations do most of the work: a check that every line is a debit or a credit, and a balance test that runs once per entry, at commit, after all its lines exist.

```sql
CREATE TABLE journal_line (
    id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    entry_id  bigint NOT NULL REFERENCES journal_entry (id),
    account   text   NOT NULL REFERENCES account (code),
    debit     numeric(20, 2) NOT NULL DEFAULT 0 CHECK (debit >= 0),
    credit    numeric(20, 2) NOT NULL DEFAULT 0 CHECK (credit >= 0),
    CHECK ((debit = 0) <> (credit = 0))   -- a debit or a credit, never both, never neither
);

-- assert_entry_balanced() sums the entry's lines and raises an error if they differ.
CREATE CONSTRAINT TRIGGER entry_must_balance
    AFTER INSERT OR UPDATE OR DELETE ON journal_line
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION assert_entry_balanced();
```

With those in place, an unbalanced entry fails at commit and disappears whole, header and lines together, and the trial balance still foots. That is the same control a reviewer applies to a journal entry, running on every write without exception. On Azure SQL Database, *ledger tables* add a further layer: a cryptographic history that lets an auditor verify no past row was altered, even by an administrator.

## Score the choice instead of arguing it

A database decision is easy to argue and hard to audit. A weighted decision matrix fixes that. Must-haves act as gates; weights rank whatever passes; and every score has a sentence behind it. The example below is illustrative, for a mid-sized manufacturer moving an open source ERP to the cloud. Your weights will differ, and that is the point of writing them down.

| Requirement | Weight | Azure SQL Database | Azure Database for PostgreSQL | Cosmos DB |
|---|---|---|---|---|
| Atomic multi-row transactions (gate) | must | Passes | Passes | Fails |
| Foreign keys and constraints | 5 | Strong | Strong | None |
| First-class support in the ERP's framework | 4 | Partial | Strong | Weak |
| Managed operations (patching, backups, failover) | 4 | Strong | Strong | Strong |
| Cost at small-business scale | 3 | Good | Good | Fair |
| Runs the same engine on-premises or another cloud | 3 | Fair | Strong | Weak |
| Writes accepted in many regions at once | 1 | Weak | Weak | Strong |

Cosmos DB scores best on the requirement a ledger barely needs, and fails the one it cannot do without. Record the matrix, the reasons behind each score and the rejected options in a short decision record. When someone asks in two years why the ERP runs on PostgreSQL, the answer is a document, not a memory.

## What lives around the ledger

The ledger is the core, but an ERP's data does not all belong in it. Put each kind of data in the store built for it:

```mermaid
flowchart LR
    ERP[ERP application] -- transactions --> DB[(Relational database<br/>the ledger)]
    ERP -- invoices and scans --> FILES[(Blob storage<br/>with retention rules)]
    PLANT[Plant or warehouse systems] -- events --> Q([Message queue])
    Q --> ERP
    DB -- nightly copy --> WH[(Reporting warehouse)]
    WH --> BI[Dashboards and reports]
```

- **Transactions stay relational.** Journal entries, orders and inventory movements need the guarantees above.
- **Files leave the database.** Scanned receipts and invoice PDFs go to blob storage, with only their links in the ledger, and lifecycle rules move them to cheaper tiers as they age. Accounting records are often kept for seven years; your accountant or counsel sets your actual period.
- **Reports do not run on the ledger.** A nightly copy to a reporting warehouse means a heavy month-end report never slows posting. The pattern is covered in [[From spreadsheets to dashboards]].
- **Machine data stays out of the ledger.** Thousands of sensor readings go to a queue or an event stream; only their business consequence (a completed work order) becomes an entry.

## Settings to decide on day one

| Setting | Lab or pilot | Production |
|---|---|---|
| Compute tier | Burstable, the smallest size | Sized from a load test, General Purpose or larger |
| High availability | Off | Zone-redundant: a standby in another datacenter, automatic failover |
| Network access | One allowed internet protocol (IP) address | Private network only, no public endpoint |
| Sign-in | A password | Microsoft Entra ID, so applications connect with managed identities and no stored password |
| Backups | 7-day retention | Up to 35 days, plus geo-redundant backup if a regional outage is a real risk |

One trap deserves its own line: on Azure Database for PostgreSQL, **geo-redundant backup can only be turned on when the server is created.** A design review that happens after go-live may be too late to change it.

## Watch-outs

- **Choosing by the demo.** The fastest benchmark rarely matters to a ledger posting a few thousand entries a day. The guarantees always do.
- **Reports on the primary database.** Month-end reporting competes with month-end posting. Move reporting to a copy.
- **Retention left at the default.** Backup retention and file retention are both settings. Decide them with whoever owns your records policy.
- **Trusting only the application.** The first integration that writes directly to the tables will find every rule the database does not enforce.

## Questions to ask your ERP vendor or partner

- Which database does the ERP support, and which features of it does it depend on?
- Does the database itself refuse an unbalanced entry or an orphan line, or only the application?
- How far back can we restore, and when did someone last prove it?
- Where do reports run, and can a heavy report slow posting?
- Can we move this database to another provider, or on-premises, without rewriting the ERP?

## Sources

- Microsoft, [Understand data store models](https://learn.microsoft.com/azure/architecture/guide/technology-choices/data-store-overview) — Microsoft's guide to choosing a data store.
- Microsoft, [Ledger overview](https://learn.microsoft.com/sql/relational-databases/security/ledger/ledger-overview) — tamper-evident tables in Azure SQL.
- Microsoft, [Backup and restore in Azure Database for PostgreSQL](https://learn.microsoft.com/azure/postgresql/flexible-server/concepts-backup-restore) — retention, point-in-time and geo-restore.
- PostgreSQL, [CREATE TRIGGER](https://www.postgresql.org/docs/current/sql-createtrigger.html) — constraint triggers and deferred checks.

## Next in the series

Choosing the database is half of protecting the books. The next paper, [[Pricing downtime: what resilience is worth]], works out how much protection against outages and data loss is worth paying for.

## Choose with the books in mind

If you are choosing a database for a new ERP, or wondering whether the one you have would pass the tests above, start with the requirements table and your own month-end. Our [[ERP consulting]] work includes assessment and selection, where this decision belongs, and the technical design is in [[ERP implementation architecture]]. The first call is a conversation about your systems and the one or two problems that matter most, and you leave with a clearer picture whether or not you hire us.

[Book a free consultation](/contact/)
