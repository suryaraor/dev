---
layout: concept
track: jpa
n: 13
slug: tx-propagation
title: "Transaction Propagation & Isolation"
gist: "Propagation decides how nested transactional methods share a transaction; isolation decides what concurrent transactions can see."
layers: [service, db]
permalink: /jpa/tx-propagation/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When one `@Transactional` method calls another, does the inner one join the outer transaction or start its own? That's **propagation**. If an audit log entry must be saved even when the business operation fails, it needs its own transaction; most of the time, joining is what you want.

**Isolation** answers a different question: while your transaction runs, what can it see of other transactions' changes? Stronger isolation prevents more anomalies but costs concurrency. Most applications run on the database default and handle the remaining races with [locking]({{ site.baseurl }}/jpa/optimistic-locking/).

**Words you'll meet below**

- **Propagation**: how a transactional method behaves when a transaction already exists.
- **`REQUIRED`**: join the existing transaction or start one (the default).
- **`REQUIRES_NEW`**: suspend the current transaction and start an independent one.
- **Isolation level**: `READ_COMMITTED`, `REPEATABLE_READ` or `SERIALIZABLE` (and `READ_UNCOMMITTED`).
- **Dirty read / non-repeatable read / phantom**: seeing uncommitted data / a row changing between reads / new rows appearing between reads.
- **MVCC**: multi-version concurrency control, how PostgreSQL lets readers and writers not block each other.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Isolation levels come from the SQL standard (1992), defined by which anomalies they forbid. Real databases implement them differently: PostgreSQL's `REPEATABLE READ` is snapshot isolation, MySQL InnoDB defaults to `REPEATABLE READ`, PostgreSQL and Oracle default to `READ COMMITTED`. Databases and isolation get a full track on the roadmap.

**In this track.** It is the advanced side of [`@Transactional`]({{ site.baseurl }}/boot/transactional/). Lost updates that isolation doesn't prevent are handled with [optimistic]({{ site.baseurl }}/jpa/optimistic-locking/) or [pessimistic locking]({{ site.baseurl }}/jpa/pessimistic-locking/). Propagation decides the scope of the [persistence context]({{ site.baseurl }}/jpa/persistence-context/).

**Where it shows up.** Audit logs that must survive rollbacks, "rollback-only" errors from nested calls, double-booking bugs, and deadlocks under load.

</details>

## The idea

Propagation options:

- `REQUIRED` (default): join or create.
- `REQUIRES_NEW`: always a new, independent transaction, on a second connection. The outer one waits.
- `NESTED`: a savepoint inside the current transaction (JDBC only, not JPA).
- `SUPPORTS`, `NOT_SUPPORTED`, `MANDATORY`, `NEVER`: run with, without, must have, must not have a transaction.

Isolation, weakest to strongest:

| Level | Prevents |
|---|---|
| `READ_UNCOMMITTED` | nothing (PostgreSQL treats it as read committed) |
| `READ_COMMITTED` | dirty reads |
| `REPEATABLE_READ` | also non-repeatable reads (in PostgreSQL also phantoms) |
| `SERIALIZABLE` | all anomalies; transactions may fail and must be retried |

## In code

```java
@Service
class AuditService {
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void record(String action) { auditRepo.save(new AuditEntry(action)); }   // commits on its own
}

@Service
class PaymentService {
    @Transactional
    public void pay(long orderId) {
        audit.record("payment attempt " + orderId);     // survives even if pay() rolls back
        // ... charge, update order; may throw
    }

    @Transactional(isolation = Isolation.SERIALIZABLE)
    @Retryable(retryFor = CannotAcquireLockException.class, maxAttempts = 3)
    public void allocateSeat(long showId) { /* check-then-insert without double booking */ }
}
```

## Pitfalls & production gotchas

- **`REQUIRES_NEW` and the connection pool.** Each one holds a second connection while the outer transaction waits. Under load, every request needs two connections and the pool can deadlock. Size the pool or avoid the pattern on hot paths.
- **"Transaction marked as rollback-only".** An inner `REQUIRED` method threw and you caught it; the shared transaction is already doomed. Let it propagate, or use `REQUIRES_NEW` for the part that may fail independently.
- **Self-invocation** ignores propagation settings entirely (see [AOP proxies]({{ site.baseurl }}/boot/aop-proxies/)).
- **Serializable without retries.** Serialization failures are expected, not bugs; the caller must retry.
- **Isolation on a joined transaction** is ignored; only the method that starts the transaction sets it.

## Interview angle

> **`REQUIRED` vs `REQUIRES_NEW`?** Join the current transaction vs suspend it and run independently, committing or rolling back on its own.
>
> **What anomalies does `READ_COMMITTED` allow?** Non-repeatable reads, phantoms and lost updates.
>
> **What's the default isolation in Spring?** `Isolation.DEFAULT`, meaning the database's default (read committed in PostgreSQL).

## My notes

<p class="empty">Nothing here yet.</p>
