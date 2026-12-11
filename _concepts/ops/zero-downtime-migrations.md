---
layout: concept
track: ops
n: 17
slug: zero-downtime-migrations
title: "Zero-Downtime Database Migrations"
gist: "Expand, migrate, contract: change schemas in backward-compatible steps so old and new application versions work during every deployment."
layers: [db, container]
permalink: /ops/zero-downtime-migrations/
---

<div class="intro" markdown="1">

**New to this? Start here.**

During a rolling or canary deployment, the old and new versions of your service run at the same time against the same database. If the new version's migration renames a column, every old pod breaks instantly. If it adds a `NOT NULL` column, old pods fail to insert. And a migration that rewrites a 200-million-row table may lock it for twenty minutes.

The answer is the **expand and contract** pattern (also called parallel change). First **expand**: add new structures alongside old ones, compatible with both versions. Then **migrate**: deploy code that writes both and backfill data in batches. Finally **contract**: once nothing uses the old structure, remove it in a later release. Each step is safe to deploy and roll back.

**Words you'll meet below**

- **Expand / contract**: add compatible structures first, remove old ones later.
- **Backfill**: copying or computing data for new columns, in batches.
- **Dual writes**: writing to old and new structures during transition.
- **Online DDL**: schema changes that don't block reads and writes for long.
- **Lock timeout**: limiting how long a migration waits for locks.
- **Concurrent index creation**: `CREATE INDEX CONCURRENTLY` in PostgreSQL.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Continuous deployment made zero-downtime schema changes essential. PostgreSQL has made many operations cheap (adding a nullable column or one with a constant default is instant), but others still rewrite tables or take strong locks. Tools like pgroll automate expand and contract.

**In this track.** This makes [deployment strategies]({{ site.baseurl }}/ops/deployment-strategies/) safe and runs in [CI/CD pipelines]({{ site.baseurl }}/ops/ci-pipelines/). It builds on [schema migrations]({{ site.baseurl }}/jpa/schema-migrations/) and [database locking]({{ site.baseurl }}/db/db-locking/) from earlier tracks, and the same compatibility thinking as [API evolution]({{ site.baseurl }}/api/api-evolution/).

**Where it shows up.** Flyway scripts reviewed with extra care, migrations split across several releases, long-running backfill jobs, and incidents caused by a single `ALTER TABLE`.

</details>

## The idea

Renaming `customer.phone` to `customer.mobile_phone`:

1. **Expand (release 1):** add `mobile_phone` (nullable). App writes both columns, reads old.
2. **Backfill:** copy `phone` to `mobile_phone` in batches.
3. **Switch reads (release 2):** app reads `mobile_phone`, still writes both.
4. **Contract (release 3):** app stops writing `phone`; then drop the column.

Rules of thumb for PostgreSQL:

- **Safe:** add a nullable column, add a column with a constant default, create an index `CONCURRENTLY`, add a constraint `NOT VALID` then `VALIDATE` separately.
- **Dangerous:** renaming or dropping columns in use, changing column types, adding `NOT NULL` without a validated check first, non-concurrent indexes on big tables.
- **Set `lock_timeout`** in migrations so they fail fast instead of queueing behind long transactions and blocking everything.
- **Backfill in batches** outside the migration transaction.

## In code

```sql
-- V42__add_mobile_phone.sql (expand)
SET lock_timeout = '3s';
ALTER TABLE customer ADD COLUMN mobile_phone text;

-- V43__index_mobile_phone.sql (Flyway: run this script outside a transaction)
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_customer_mobile_phone ON customer (mobile_phone);

-- later, after backfill and full switch: make it NOT NULL without a long lock
ALTER TABLE customer ADD CONSTRAINT customer_mobile_phone_nn CHECK (mobile_phone IS NOT NULL) NOT VALID;
ALTER TABLE customer VALIDATE CONSTRAINT customer_mobile_phone_nn;   -- scans without blocking writes
ALTER TABLE customer ALTER COLUMN mobile_phone SET NOT NULL;          -- uses the validated check
ALTER TABLE customer DROP CONSTRAINT customer_mobile_phone_nn;
```

```java
// batch backfill job (idempotent, resumable)
int updated;
do {
    updated = jdbc.update("""
        UPDATE customer SET mobile_phone = phone
        WHERE id IN (SELECT id FROM customer WHERE mobile_phone IS NULL AND phone IS NOT NULL LIMIT 5000)""");
} while (updated > 0);
```

## Pitfalls & production gotchas

- **Renames and drops in one release**, breaking pods still running the old version.
- **Long table rewrites** (type changes) taking exclusive locks.
- **Migrations waiting on locks** behind a long transaction, then blocking every query queued behind them.
- **Backfills in one giant transaction**, bloating WAL and locking rows.
- **Forgetting the contract step**, leaving dead columns forever.

## Interview angle

> **How do you rename a column without downtime?** Expand and contract: add the new column, write both, backfill, switch reads, stop writing the old one, then drop it in a later release.
>
> **Why do schema changes need to be backward compatible?** During rolling deployments old and new versions run together against the same database.
>
> **How do you add an index to a large PostgreSQL table safely?** `CREATE INDEX CONCURRENTLY`, outside a transaction, with a lock timeout.

## My notes

<p class="empty">Nothing here yet.</p>
