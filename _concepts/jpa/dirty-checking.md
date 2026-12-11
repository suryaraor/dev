---
layout: concept
track: jpa
n: 4
slug: dirty-checking
title: "Dirty Checking & Flushing"
gist: "Hibernate compares managed entities with their loaded snapshot and writes only the changes, at flush time."
layers: [repository]
permalink: /jpa/dirty-checking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In JPA you usually don't write `UPDATE` statements. You load an entity, change a field with a normal setter or domain method, and when the transaction commits, Hibernate works out what changed and sends the `UPDATE` for you. This is **dirty checking**.

The moment Hibernate actually sends pending SQL to the database is called a **flush**. It happens at commit, before some queries, or when you ask for it. Knowing when flushing happens explains why errors sometimes appear far from the line that caused them.

**Words you'll meet below**

- **Dirty**: an entity whose fields differ from the state that was loaded.
- **Snapshot**: the copy of the loaded state Hibernate keeps for comparison.
- **Flush**: sending pending INSERT, UPDATE and DELETE statements to the database (without committing).
- **Flush mode**: when automatic flushes happen: `AUTO` (default) or `COMMIT`.
- **Write-behind**: delaying SQL until flush so it can be ordered and batched.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Dirty checking is the "unit of work" half of the ORM: collect changes, write them together in a safe order. It is what makes JPA code look like plain object manipulation. The cost is hidden work at flush time, which matters for large persistence contexts.

**In this track.** It operates on the [persistence context]({{ site.baseurl }}/jpa/persistence-context/). `@Transactional(readOnly = true)` turns it off (see [`@Transactional`]({{ site.baseurl }}/boot/transactional/)). Write-behind is what lets Hibernate group statements into [JDBC batches]({{ site.baseurl }}/jpa/batching/), and the version check of [optimistic locking]({{ site.baseurl }}/jpa/optimistic-locking/) runs during the flush.

**Where it shows up.** "Why did my entity get updated when I never called save?", constraint violations reported at commit rather than on the line that caused them, and slow commits in batch jobs.

</details>

## The idea

- When an entity is loaded, Hibernate stores a snapshot of its state.
- At flush, it compares every managed entity with its snapshot and issues an `UPDATE` for each dirty one. By default the `UPDATE` sets all columns; `@DynamicUpdate` sets only the changed ones.
- **When does flush happen (`FlushMode.AUTO`)?** Before commit; before a JPQL/HQL query whose tables have pending changes; before a native query (Hibernate is conservative); and on an explicit `flush()`.
- Statement order at flush: inserts, updates, collection changes, deletes. That order can surprise you with unique constraints.

## In code

```java
@Transactional
public void close(long orderId) {
    Order o = orders.findById(orderId).orElseThrow();
    o.close();                       // status = CLOSED, closedAt = now
}                                    // flush at commit: UPDATE orders SET ... WHERE id = ?

@Transactional
public void importLine(long orderId, LineDto dto) {
    Order o = orders.findById(orderId).orElseThrow();
    o.addLine(dto.sku(), dto.qty());
    orders.flush();                  // surface constraint errors HERE, not at commit
    audit.record(o.getId());
}

@Transactional(readOnly = true)      // no snapshots, no dirty checking: cheaper for reads
public OrderView view(long id) { /* ... */ }
```

## Pitfalls & production gotchas

- **Accidental updates.** A setter called for display formatting ("trim the name") in a transactional method gets saved. Keep entities free of display logic, and read with `readOnly = true`.
- **Errors at a distance.** A constraint violation from a change made 200 lines earlier appears at commit. Flush explicitly where you want errors surfaced.
- **Huge contexts.** Dirty checking cost grows with every managed entity; `clear()` regularly in batch work.
- **Unique constraint swaps.** Deleting and re-inserting a row with the same unique value in one flush fails because inserts run before deletes; flush between them.
- **Mutable embedded types and `@Convert` types** need correct `equals`, or Hibernate sees them as always dirty.

## Interview angle

> **What is dirty checking?** At flush, Hibernate compares managed entities with their loaded snapshot and issues updates for changes, so explicit `save()` isn't needed.
>
> **Flush vs commit?** Flush sends SQL within the transaction; commit makes it permanent. A flushed change can still roll back.
>
> **How do you avoid dirty checking for reads?** Read-only transactions, read-only queries (`QueryHints.READ_ONLY`), or DTO projections that aren't entities at all.

## My notes

<p class="empty">Nothing here yet.</p>
