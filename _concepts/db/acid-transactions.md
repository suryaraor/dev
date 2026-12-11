---
layout: concept
track: db
n: 9
slug: acid-transactions
title: "ACID Transactions"
gist: "Atomicity, consistency, isolation and durability: the guarantees that let you treat several changes as one safe unit."
layers: [service, db]
permalink: /db/acid-transactions/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Moving money between two accounts means two updates: subtract here, add there. If the server crashes in between, or another transaction reads halfway through, money disappears or appears. A **transaction** groups the changes so they behave as one unit.

**ACID** names the guarantees. **Atomicity**: all changes happen or none do. **Consistency**: constraints hold before and after. **Isolation**: concurrent transactions don't see each other's half-done work (to a configurable degree). **Durability**: once committed, changes survive crashes. These guarantees are the main reason relational databases remain the default for business data.

**Words you'll meet below**

- **Transaction**: a sequence of operations treated as a single unit.
- **Commit / rollback**: make the changes permanent / discard them.
- **Atomicity, consistency, isolation, durability**: the ACID properties.
- **WAL**: the write-ahead log, which makes durability and crash recovery possible.
- **Autocommit**: each statement as its own transaction, the JDBC default.
- **Savepoint**: a point inside a transaction you can roll back to.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** ACID was formalised in the early 1980s. Distributed systems often give it up for availability and scale (the BASE approach and eventual consistency), then rebuild pieces of it with sagas and idempotency. NewSQL databases (CockroachDB, Spanner, YugabyteDB) offer ACID across many machines.

**In this track.** Isolation gets its own pages ([isolation levels]({{ site.baseurl }}/db/isolation-levels/), [MVCC]({{ site.baseurl }}/db/mvcc/), [locking]({{ site.baseurl }}/db/db-locking/)). On the Spring side, transactions are managed with [`@Transactional`]({{ site.baseurl }}/boot/transactional/) and [propagation]({{ site.baseurl }}/jpa/tx-propagation/). Across services, ACID ends and [sagas]({{ site.baseurl }}/micro/sagas/) begin.

**Where it shows up.** Every write path, the "keep transactions short" rule, long-running transactions blocking vacuum, and partial-failure bugs when work spans the database and an external API.

</details>

## The idea

- **Group what must succeed together**, and nothing more: a transaction should be short and contain only database work.
- **No external calls inside transactions** (HTTP, email, messaging): they hold locks and connections while waiting, and can't be rolled back. Use the outbox pattern to publish after commit.
- **Durability** comes from the WAL: the commit returns only after the log is flushed (`synchronous_commit`).
- **Consistency** is enforced by constraints and by your code; the database checks constraints at statement end or, for `DEFERRABLE` ones, at commit.
- **Errors:** in PostgreSQL, any error aborts the whole transaction; you must roll back (or use a savepoint) before continuing.

## In code

```sql
begin;
update account set balance = balance - 100 where id = 1 and balance >= 100;   -- check affected rows = 1
update account set balance = balance + 100 where id = 2;
insert into ledger_entry (from_id, to_id, amount) values (1, 2, 100);
commit;
```

```java
@Transactional
public void transfer(long from, long to, BigDecimal amount) {
    int debited = jdbc.update("update account set balance = balance - ? where id = ? and balance >= ?", amount, from, amount);
    if (debited != 1) throw new InsufficientFundsException();     // runtime exception -> rollback
    jdbc.update("update account set balance = balance + ? where id = ?", amount, to);
    ledger.record(from, to, amount);
    events.publishEvent(new TransferCompleted(from, to, amount)); // handled AFTER_COMMIT, not inside
}
```

## Pitfalls & production gotchas

- **Long transactions** hold locks, block other writers, keep connections busy and stop vacuum cleaning old row versions.
- **Idle in transaction**: a connection that started a transaction and is waiting on application code; set `idle_in_transaction_session_timeout`.
- **External calls inside the transaction**: the payment succeeded but the commit failed, or vice versa.
- **Swallowed exceptions** inside `@Transactional` leaving a transaction marked rollback-only.
- **Read-modify-write without isolation thought** (reading a balance, computing in Java, writing back) loses updates.

## Interview angle

> **What does ACID stand for?** Atomicity, consistency, isolation, durability.
>
> **How does a database guarantee durability?** It writes changes to a write-ahead log and flushes it to disk before acknowledging the commit; after a crash it replays the log.
>
> **Why shouldn't you call external services inside a transaction?** They're slow (holding locks and connections) and can't be rolled back, causing inconsistencies; publish after commit instead.

## My notes

<p class="empty">Nothing here yet.</p>
