---
layout: concept
track: db
n: 10
slug: isolation-levels
title: "Isolation Levels & Concurrency Anomalies"
gist: "How much concurrent transactions may see of each other: from read committed to serializable, and the anomalies each level allows."
layers: [service, db]
permalink: /db/isolation-levels/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Perfect isolation would make every transaction behave as if it ran alone, one after another. That's expensive, so databases offer **isolation levels**: weaker levels allow more concurrency but also certain **anomalies**, where concurrent transactions see or produce results no serial order would.

PostgreSQL defaults to **read committed**: each statement sees data committed before it started. That's fine for most work, but it allows **lost updates** and **write skew** if you read, decide in code and then write. Knowing which anomaly can bite a given piece of logic, and whether to fix it with a stronger level, a lock or a constraint, is a core backend skill.

**Words you'll meet below**

- **Dirty read**: seeing another transaction's uncommitted changes (PostgreSQL never allows this).
- **Non-repeatable read**: reading the same row twice and getting different values.
- **Phantom**: re-running a query and getting new rows.
- **Lost update**: two read-modify-write cycles where one overwrites the other.
- **Write skew**: two transactions each check a condition, then write different rows, together breaking a rule.
- **Read committed / repeatable read / serializable**: PostgreSQL's three effective levels.
- **Serialization failure**: an error (SQLSTATE 40001) the app must retry.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The SQL standard defines levels by the anomalies they prevent, but real databases differ: PostgreSQL's repeatable read is snapshot isolation, and its serializable is SSI (serializable snapshot isolation), which detects dangerous patterns and aborts one transaction. Martin Kleppmann's *Designing Data-Intensive Applications* has the clearest explanation of these anomalies.

**In this track.** Isolation is implemented with [MVCC]({{ site.baseurl }}/db/mvcc/) snapshots plus [locks]({{ site.baseurl }}/db/db-locking/). It's the I in [ACID]({{ site.baseurl }}/db/acid-transactions/). In JPA, lost updates are prevented with [optimistic]({{ site.baseurl }}/jpa/optimistic-locking/) or [pessimistic]({{ site.baseurl }}/jpa/pessimistic-locking/) locking; Spring sets levels via `@Transactional(isolation = ...)`.

**Where it shows up.** Inventory oversell, double-booked appointments, "at least one doctor on call" rules, balance checks, and retry loops for serialization failures.

</details>

## The idea

| Level (PostgreSQL) | Snapshot | Prevents | Still allows |
|---|---|---|---|
| Read committed (default) | Per statement | Dirty reads | Non-repeatable reads, phantoms, lost updates, write skew |
| Repeatable read | Per transaction | + non-repeatable reads, phantoms, lost updates (errors on conflicting update) | Write skew |
| Serializable | Per transaction + conflict detection | All anomalies | Nothing, but transactions may fail and need retrying |

Fixing anomalies, cheapest first:

- **Atomic updates** in one statement: `update stock set qty = qty - 1 where sku = ? and qty > 0`.
- **Constraints**: unique and exclusion constraints make the database reject conflicting writes.
- **Optimistic locking** with a version column.
- **Explicit locks**: `SELECT ... FOR UPDATE` on the rows you'll decide on.
- **Serializable** for complex invariants, with automatic retries.

## In code

```sql
-- write skew under read committed / repeatable read:
-- rule: at least one doctor on call per shift
-- T1: select count(*) from on_call where shift = 7;  -> 2
-- T2: select count(*) from on_call where shift = 7;  -> 2
-- T1: delete from on_call where shift = 7 and doctor = 'A';
-- T2: delete from on_call where shift = 7 and doctor = 'B';
-- both commit: nobody on call. Serializable makes one fail with SQLSTATE 40001.
```

```java
@Transactional(isolation = Isolation.SERIALIZABLE)
@Retryable(retryFor = CannotAcquireLockException.class, maxAttempts = 3, backoff = @Backoff(delay = 50, multiplier = 2))
public void leaveOnCall(long shift, String doctor) {
    int remaining = onCall.countByShift(shift);
    if (remaining <= 1) throw new LastDoctorException();
    onCall.delete(shift, doctor);
}
```

## Pitfalls & production gotchas

- **Assuming `@Transactional` means "safe"**: at read committed it doesn't prevent lost updates or write skew.
- **Serializable without retries**: serialization failures are normal at that level and must be retried (the whole transaction).
- **Retrying inside the transaction** instead of starting a new one.
- **Mixing levels** without understanding: serializable guarantees only hold among transactions that are also serializable.
- **Long repeatable-read transactions** seeing stale data and conflicting late.

## Interview angle

> **What is PostgreSQL's default isolation level and what can go wrong?** Read committed; it allows lost updates and write skew in read-then-write logic.
>
> **What is write skew?** Two transactions read overlapping data, each makes a decision, and they write different rows so that together they violate a rule.
>
> **How do you prevent lost updates?** Atomic update statements, optimistic version checks, `SELECT ... FOR UPDATE`, or a stronger isolation level.

## My notes

<p class="empty">Nothing here yet.</p>
