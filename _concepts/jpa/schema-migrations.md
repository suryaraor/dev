---
layout: concept
track: jpa
n: 20
slug: schema-migrations
title: "Schema Migrations with Flyway"
gist: "Version every schema change as an ordered SQL script, applied automatically and identically in every environment."
layers: [db, container]
permalink: /jpa/schema-migrations/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Your database schema changes as the application grows: new tables, new columns, new indexes. Those changes have to happen in the same order on every developer's machine, in test and in production, and production already has data you can't lose.

**Flyway** keeps a numbered list of SQL scripts in your project (`V1__create_orders.sql`, `V2__add_status.sql`, ...). At startup it checks which ones the database has already run, recorded in a history table, and applies only the new ones. The schema becomes versioned code, reviewed and deployed like everything else, instead of something Hibernate guesses or someone runs by hand.

**Words you'll meet below**

- **Migration**: one versioned change to the schema or data.
- **Versioned migration**: `V<n>__description.sql`, run exactly once, in order.
- **Repeatable migration**: `R__description.sql`, rerun whenever its contents change (views, functions).
- **Schema history table**: `flyway_schema_history`, recording what has run and its checksum.
- **`ddl-auto`**: Hibernate's option to create or update the schema from entities; for development only.
- **Expand and contract**: changing a schema in backward-compatible steps so old and new app versions run side by side.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Database migrations are version control for your schema, the same idea as [Git](https://suryarao.in/msds/pds/git/) for code, and part of [reproducible](https://suryarao.in/msds/pds/reproducibility/) delivery. Liquibase is Flyway's main alternative in Java; Rails, Django and Prisma each have their own migration tools. Zero-downtime deployment depends on writing migrations that both the old and new versions of the app can live with.

**In this track.** Flyway runs at startup through [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/), before JPA initializes. The tables it creates must match your [entity mappings]({{ site.baseurl }}/jpa/entity-mapping/) (`ddl-auto: validate` checks this). [Test slices with Testcontainers]({{ site.baseurl }}/boot/testing-slices/) run your migrations against a real database on every build.

**Where it shows up.** Every deployment that touches the database, and the outage caused by renaming a column the still-running old pods were reading.

</details>

## The idea

- Add `flyway-core` (plus `flyway-database-postgresql` for PostgreSQL). Scripts go in `src/main/resources/db/migration`.
- Set `spring.jpa.hibernate.ddl-auto=validate` (or `none`) everywhere except throwaway local experiments.
- **Never edit an applied migration.** Flyway checksums them; fix forward with a new version.
- **Zero-downtime changes use expand and contract.** To rename a column: add the new column; deploy code that writes both and reads the new; backfill; deploy code that uses only the new; drop the old column in a later release.
- Big data backfills belong in batches, not one giant `UPDATE` in a migration that locks a table.
- On PostgreSQL, create indexes on large tables with `CREATE INDEX CONCURRENTLY` (in a migration that isn't wrapped in a transaction).

## In code

```text
src/main/resources/db/migration/
  V1__create_customer_and_orders.sql
  V2__add_order_status.sql
  V3__index_orders_status_created.sql
  R__order_summary_view.sql
```

```sql
-- V2__add_order_status.sql  (expand: nullable first, default for new rows)
alter table orders add column status varchar(20);
alter table orders alter column status set default 'OPEN';
update orders set status = 'OPEN' where status is null;     -- small table; batch it if large
alter table orders alter column status set not null;
```

```yaml
spring:
  jpa:
    hibernate:
      ddl-auto: validate          # fail at startup if entities and schema disagree
  flyway:
    baseline-on-migrate: true     # only when adopting Flyway on an existing database
```

## Pitfalls & production gotchas

- **`ddl-auto: update` in production** never drops or renames anything correctly, can't be reviewed, and has caused real data loss. Use migrations.
- **Editing an applied script** fails startup with a checksum mismatch in every environment that ran it.
- **Breaking changes during rolling deploys.** Old pods still run against the new schema for minutes; dropping or renaming a column they use breaks them. Expand and contract.
- **Long locks.** `ALTER TABLE` with a default on old PostgreSQL versions, or adding a `NOT NULL` column to a big table, can lock it; check each statement's locking behaviour.
- **Several instances migrating at once.** Flyway takes a database lock, but slow migrations delay every pod's startup and can trip probes. Some teams run migrations as a separate job before the deploy.

## Interview angle

> **Why not let Hibernate manage the schema?** `ddl-auto` can't express data migrations, renames or safe ordering, and isn't reviewable. Migrations are versioned, repeatable and identical everywhere.
>
> **How do you rename a column without downtime?** Expand and contract: add, dual-write, backfill, switch reads, then drop in a later release.
>
> **What happens if you edit a migration that has already run?** Flyway's checksum validation fails at startup; you add a new migration instead (or `repair` in a genuine emergency).

## My notes

<p class="empty">Nothing here yet.</p>
