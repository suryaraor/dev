---
layout: concept
track: jpa
n: 3
slug: persistence-context
title: "The Persistence Context & Entity States"
gist: "Within a transaction, Hibernate keeps one managed copy of each loaded row and tracks every change to it."
layers: [repository]
permalink: /jpa/persistence-context/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When you load an `Order` through JPA, Hibernate doesn't just hand you an object and forget it. It keeps a reference in a per-transaction memory area called the **persistence context**. Load the same order again in that transaction and you get the very same object, without another query.

Because Hibernate remembers what it loaded, it can also notice when you change it, and write the change to the database automatically at commit. To use JPA well you need to know which state each object is in: new, managed, detached or removed.

**Words you'll meet below**

- **Persistence context**: the set of managed entities for one `EntityManager`, usually one per transaction.
- **First-level cache**: the persistence context acting as a cache keyed by entity type and id.
- **Managed**: tracked by the persistence context; changes will be saved.
- **Transient (new)**: created with `new`, not yet known to JPA.
- **Detached**: was managed, but the persistence context closed; changes are no longer tracked.
- **Removed**: scheduled for deletion at flush.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The persistence context implements two patterns from Martin Fowler's *Patterns of Enterprise Application Architecture*: the **identity map** (one object per row) and the **unit of work** (track changes, write them together). Entity Framework's `DbContext` and SQLAlchemy's `Session` work the same way.

**In this track.** In Spring its lifetime is bound to the [`@Transactional`]({{ site.baseurl }}/boot/transactional/) boundary. Change tracking is [dirty checking]({{ site.baseurl }}/jpa/dirty-checking/). Touching a lazy association after it closes is the [`LazyInitializationException`]({{ site.baseurl }}/jpa/fetch-types/). Its memory use is why [batching]({{ site.baseurl }}/jpa/batching/) needs periodic `flush` and `clear`.

**Where it shows up.** "I changed the object but didn't call save, and it was updated anyway", "I called save but nothing happened yet", and batch jobs running out of memory after 100,000 rows.

</details>

## The idea

The four states and how objects move between them:

- **Transient** to **managed**: `persist()` (Spring Data `save()` on a new entity).
- Loaded with `find()` or a query: **managed**.
- **Managed** to **detached**: the transaction ends, or `detach()`, `clear()`.
- **Detached** to **managed**: `merge()` returns a *new* managed copy; the argument stays detached.
- **Managed** to **removed**: `remove()`; deleted at flush.

Within one persistence context, each (entity type, id) maps to exactly one Java object, and `find()` checks the context before hitting the database.

Spring Data's `save()` calls `persist()` if the entity is new (null id, or a null `@Version`) and `merge()` otherwise.

## In code

```java
@Transactional
public void rename(long id, String name) {
    Customer a = customers.findById(id).orElseThrow();   // SELECT
    Customer b = customers.findById(id).orElseThrow();   // no SQL: same persistence context
    assert a == b;
    a.setName(name);                                      // no save() needed
}                                                         // commit: flush -> UPDATE customer ...

public Customer detachedExample(long id) {
    Customer c = txTemplate.execute(s -> customers.findById(id).orElseThrow());
    c.setName("changed");         // detached: nothing is saved
    return customers.save(c);     // merge: SELECT + UPDATE; use the RETURNED object afterwards
}
```

## Pitfalls & production gotchas

- **Ignoring `merge`'s return value.** The object you passed stays detached; keep using it and later changes are lost.
- **Calling `save()` on managed entities** is harmless but misleading; for detached ones it costs an extra `SELECT`.
- **Long-lived persistence contexts** (huge transactions, batch jobs) hold every loaded entity in memory and make each flush slower.
- **Stale reads within a transaction.** A bulk `UPDATE` query bypasses the context, so managed objects keep old values. Use `@Modifying(clearAutomatically = true)`.

## Interview angle

> **What is the persistence context?** The set of managed entity instances for an `EntityManager`; it is an identity map, a first-level cache and a unit of work.
>
> **`persist` vs `merge`?** `persist` makes the given new object managed; `merge` copies a detached object's state onto a managed instance and returns that instance.
>
> **Why can loading the same entity twice issue only one query?** The first-level cache returns the instance already in the persistence context.

## My notes

<p class="empty">Nothing here yet.</p>
