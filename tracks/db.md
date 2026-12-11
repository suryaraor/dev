---
layout: track
slug: db
title: "Databases & SQL"
permalink: /db/
---

## Why this track

JPA hides the database until the day it doesn't: a page takes eight seconds, a migration locks a table, two users book the same seat, or the database runs out of connections at peak. This track is the database side of backend work, with PostgreSQL as the example: modelling and constraints, the SQL you actually need (joins, aggregates, window functions, CTEs), indexes and query plans, transactions, isolation and MVCC, and the operational side (pooling, partitioning, replicas, backups), plus when Redis or a NoSQL store earns its place.

### At a glance

| | |
|---|---|
| Stack | PostgreSQL 16, HikariCP, Spring JDBC and Spring Data, Redis |
| Prerequisites | [JPA & Hibernate](../jpa/) helps, but isn't required |
| The one-sentence summary | Let constraints guard the data, let indexes and plans guide performance, and keep transactions short |

### Track map

**1 · Modelling**: [Relational model & constraints](relational-model/) · [Normalization](normalization/)

**2 · SQL you'll use every week**: [Joins](sql-joins/) · [Aggregation & window functions](aggregation-window/) · [CTEs & recursive queries](ctes-subqueries/)

**3 · Performance**: [Indexes](indexes/) · [Partial, covering, GIN & BRIN](index-types/) · [Query plans](query-plans/) · [Performance triage](db-performance/)

**4 · Transactions & concurrency**: [ACID](acid-transactions/) · [Isolation levels](isolation-levels/) · [MVCC & vacuum](mvcc/) · [Row locks & deadlocks](db-locking/)

**5 · Running PostgreSQL**: [Connection pooling](connection-pooling/) · [PostgreSQL power features](postgres-features/) · [Partitioning](partitioning/) · [Replication & sharding](replication/) · [Backups & PITR](backup-recovery/)

**6 · Beyond relational**: [Redis](redis/) · [NoSQL models](nosql/)

## My notes

<p class="empty">Nothing here yet.</p>
