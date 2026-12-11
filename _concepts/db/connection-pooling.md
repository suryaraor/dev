---
layout: concept
track: db
n: 13
slug: connection-pooling
title: "Connection Pooling with HikariCP"
gist: "Reuse a small set of database connections; size the pool for the database, not for the number of request threads."
layers: [repository, db]
permalink: /db/connection-pooling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Opening a database connection is slow: a network handshake, TLS, authentication, and in PostgreSQL a whole new server process. So applications keep a **pool** of open connections and lend them out to whichever code needs one, returning them afterwards. Spring Boot uses **HikariCP** by default.

The counterintuitive part is sizing. A database server can only do a limited amount of work at once (roughly a few times its CPU cores). Giving every service instance 100 connections doesn't make it faster; it makes the database thrash. Small pools, short transactions and sensible timeouts make far more difference.

**Words you'll meet below**

- **Connection pool**: a set of reusable open connections.
- **`maximumPoolSize`**: the most connections the pool will open.
- **`connectionTimeout`**: how long a caller waits for a free connection before failing.
- **Pending threads**: callers waiting for a connection.
- **`max_connections`**: PostgreSQL's server-wide connection limit.
- **PgBouncer**: an external pooler multiplexing many client connections onto few server connections.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Pooling is used for any expensive resource (threads, HTTP connections, database sessions). The sizing rule comes from queueing theory: beyond the point where the database's CPUs and disks are busy, more concurrency only adds waiting, the same idea as [thread pool sizing]({{ site.baseurl }}/conc/pool-sizing/).

**In this track.** Short [transactions]({{ site.baseurl }}/db/acid-transactions/) return connections quickly; [locks]({{ site.baseurl }}/db/db-locking/) held while waiting tie them up. [Virtual threads]({{ site.baseurl }}/conc/virtual-threads/) make the pool the bottleneck. Hikari metrics show up through [Actuator]({{ site.baseurl }}/boot/actuator/).

**Where it shows up.** "Connection is not available, request timed out after 30000ms" errors, `max_connections` exhaustion when autoscaling adds pods, and PgBouncer in front of busy PostgreSQL clusters.

</details>

## The idea

- **Start small**: 10 connections per instance is a sensible default (Hikari's default). The often-quoted formula is connections ≈ cores × 2 + effective spindles, for the *database server*, shared by all instances.
- **Total connections** = pool size × instances (× services). Keep it well under `max_connections`; autoscaling multiplies it.
- **Fail fast:** a `connectionTimeout` of a few seconds, rather than 30, surfaces exhaustion quickly.
- **Find the cause of exhaustion**, which is usually long transactions, external calls inside transactions, leaks, or open-session-in-view holding connections during view rendering.
- **PgBouncer in transaction mode** when you have many instances; beware it breaks session features (session-level prepared statements in older setups, advisory locks, `SET`).
- **Watch** `hikaricp_connections_pending`, `hikaricp_connections_usage_seconds`, `hikaricp_connections_timeout_total`.

## In code

```yaml
spring:
  datasource:
    hikari:
      maximum-pool-size: 10
      minimum-idle: 10                 # fixed-size pool, Hikari's recommendation
      connection-timeout: 3000         # ms to wait for a connection
      max-lifetime: 1800000            # below any server or firewall idle cut-off
      leak-detection-threshold: 20000  # log a stack trace if a connection is held > 20 s
  jpa:
    open-in-view: false                # don't hold connections while rendering responses
```

```text
HikariPool-1 - Connection is not available, request timed out after 3001ms
  (total=10, active=10, idle=0, waiting=37)
-> all connections busy: look for slow queries, long transactions, or calls to other services inside @Transactional
```

## Pitfalls & production gotchas

- **Huge pools** (100+ per instance) overloading the database and making everything slower.
- **Autoscaling** from 4 to 40 pods multiplying connections past `max_connections`.
- **Open session in view** (Spring Boot's default, with a warning) keeping connections during JSON serialisation and lazy loading.
- **Nested `REQUIRES_NEW`** needing two connections per request, which can deadlock a small pool (see [deadlocks]({{ site.baseurl }}/conc/deadlocks/)).
- **`max-lifetime` longer than a firewall's idle timeout**, causing broken connections.

## Interview angle

> **How big should a connection pool be?** Small, sized for what the database can process concurrently and shared across instances; often around 10 per instance.
>
> **What causes "connection not available" timeouts?** Connections held too long (slow queries, long or idle transactions, external calls, leaks) or too many concurrent requests for the pool.
>
> **When would you use PgBouncer?** Many application instances or short-lived clients, to multiplex them onto a limited number of PostgreSQL connections.

## My notes

<p class="empty">Nothing here yet.</p>
