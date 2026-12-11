---
layout: concept
track: db
n: 17
slug: backup-recovery
title: "Backups, Point-in-Time Recovery & Restore Drills"
gist: "Base backups plus archived WAL let you restore to any second; a backup you haven't restored is only a hope."
layers: [db]
permalink: /db/backup-recovery/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Databases fail in boring ways: a bad migration drops a column, a script deletes the wrong customer's data, a disk dies, someone runs a query on production thinking it's staging. Replicas don't help with most of these, because they faithfully copy the mistake.

You need **backups**, and specifically **point-in-time recovery** (PITR): a periodic full copy of the database plus a continuous archive of the write-ahead log, so you can restore to the state just *before* the mistake. And you need to **practise restoring**, because the time to discover your backups don't work is not during an outage.

**Words you'll meet below**

- **Logical backup**: SQL or archive dump of data (`pg_dump`).
- **Physical backup**: a copy of the data files (`pg_basebackup`, pgBackRest).
- **WAL archiving**: continuously copying write-ahead log segments to safe storage.
- **PITR**: restoring a base backup and replaying WAL up to a chosen moment.
- **RPO**: recovery point objective, how much data you can afford to lose.
- **RTO**: recovery time objective, how long recovery may take.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Managed databases include automated backups and PITR (typically 7 to 35 days of retention), which covers most needs; you still own testing restores and protecting backups from deletion (separate accounts, immutability). The 3-2-1 rule (three copies, two media, one off-site) still applies.

**In this track.** PITR relies on the same WAL as [durability]({{ site.baseurl }}/db/acid-transactions/) and [replication]({{ site.baseurl }}/db/replication/). [Partitioning]({{ site.baseurl }}/db/partitioning/) eases archiving old data. Careful [migrations]({{ site.baseurl }}/jpa/schema-migrations/) reduce how often you need a restore.

**Where it shows up.** Incident response after accidental deletes, compliance requirements, environment refreshes (restoring production to staging, with masking), and disaster recovery plans.

</details>

## The idea

- **Physical backups + WAL archiving** (pgBackRest, WAL-G, or the managed service) for PITR; **logical dumps** for portability, single-table restores and long-term archives.
- **Set RPO and RTO** with the business, then design: PITR gives RPO of seconds to minutes; restore time grows with database size.
- **Store backups elsewhere:** another region and account, encrypted, with immutability or retention locks against ransomware and accidental deletion.
- **Restore regularly** to a scratch environment and verify the data; automate it.
- **Partial recovery:** restore to a side instance at the moment before the mistake, then copy back just the affected rows.
- **Masking:** never restore production personal data into lower environments without anonymisation.

## In code

```bash
# logical backup of one database, compressed custom format, and a single-table restore
pg_dump -Fc -d shop -f shop-2026-12-10.dump
pg_restore -d shop_scratch -t customer shop-2026-12-10.dump

# pgBackRest: full backup, then restore to just before a bad deploy
pgbackrest --stanza=shop --type=full backup
pgbackrest --stanza=shop --type=time "--target=2026-12-10 14:02:00+00" --target-action=promote restore
```

```bash
# AWS RDS: point-in-time restore to a new instance, then copy back what you need
aws rds restore-db-instance-to-point-in-time \
  --source-db-instance-identifier shop-prod \
  --target-db-instance-identifier shop-pitr-1402 \
  --restore-time 2026-12-10T14:02:00Z
```

## Pitfalls & production gotchas

- **Never testing restores**, then finding missing WAL segments, wrong permissions or a 14-hour restore time during the incident.
- **Backups in the same account** as production, deleted along with it by an attacker or a careless script.
- **Relying on replicas** as backups.
- **Restoring the whole database** to fix one table, losing everything written since; restore to the side and copy back.
- **Production data in test environments** without masking, a privacy and compliance breach.

## Interview angle

> **What is point-in-time recovery?** Restoring a base backup and replaying archived WAL up to a chosen time, such as just before an accidental delete.
>
> **RPO vs RTO?** RPO is the maximum acceptable data loss; RTO is the maximum acceptable recovery time.
>
> **Why isn't replication a backup?** Replicas copy mistakes immediately; backups let you go back in time.

## My notes

<p class="empty">Nothing here yet.</p>
