---
layout: concept
track: jpa
n: 14
slug: optimistic-locking
title: "Optimistic Locking with @Version"
gist: "Detect concurrent edits with a version column and reject the stale update instead of silently overwriting it."
layers: [repository, db]
permalink: /jpa/optimistic-locking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Two support agents open the same customer record. Agent A changes the phone number and saves. Agent B, still looking at the old data, changes the address and saves. B's save writes the old phone number back over A's change. That's a **lost update**, and default isolation levels don't stop it.

**Optimistic locking** assumes conflicts are rare and checks at save time. Each row carries a **version** number. Hibernate's `UPDATE` says "set these values *where the version is still 7*" and bumps it to 8. If someone else got there first, no row matches, and Hibernate throws an exception instead of overwriting their work.

**Words you'll meet below**

- **Lost update**: one transaction's write silently overwriting another's.
- **`@Version`**: a numeric or timestamp field Hibernate checks and increments on every update.
- **`OptimisticLockException`**: thrown (as Spring's `ObjectOptimisticLockingFailureException`) when the version no longer matches.
- **ETag / `If-Match`**: the HTTP way to carry a version to the client and back.
- **Retry**: re-reading the latest data and applying the change again.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Optimistic concurrency control is everywhere: Git refuses a push when the remote moved on, HTTP uses ETags with `If-Match`, DynamoDB has conditional writes, and compare-and-swap is the same idea at CPU level. It suits workloads where conflicts are rare and holding locks would be expensive.

**In this track.** It fills the gap that [isolation levels]({{ site.baseurl }}/jpa/tx-propagation/) leave. The version check runs during the [flush]({{ site.baseurl }}/jpa/dirty-checking/). When conflicts are frequent, [pessimistic locking]({{ site.baseurl }}/jpa/pessimistic-locking/) is the alternative. The version also tells Spring Data whether an entity is new (see [persistence context]({{ site.baseurl }}/jpa/persistence-context/)).

**Where it shows up.** Edit forms, inventory counts, account balances and any long "read, think, write" interaction, including ones that span several HTTP requests.

</details>

## The idea

- Add `@Version private long version;` (or `Integer`, `Long`, or a timestamp). Hibernate manages it; never set it yourself.
- Every `UPDATE` becomes `... set ..., version = 8 where id = ? and version = 7`. Zero rows updated means a conflict.
- **Across HTTP requests:** send the version to the client (in the DTO or as an `ETag`), receive it back, and compare it before applying changes. Otherwise you only detect conflicts within one transaction.
- On conflict: return `409 Conflict` (or `412 Precondition Failed` with `If-Match`), or retry automatically when the operation can be safely reapplied.

## In code

```java
@Entity
public class Product {
    @Id @GeneratedValue private Long id;
    private int stock;
    @Version private long version;

    public void reserve(int qty) {
        if (stock < qty) throw new OutOfStockException(id);
        stock -= qty;
    }
}

@Service
class StockService {
    @Retryable(retryFor = ObjectOptimisticLockingFailureException.class, maxAttempts = 3,
               backoff = @Backoff(delay = 50, multiplier = 2))
    @Transactional
    public void reserve(long productId, int qty) {
        products.findById(productId).orElseThrow().reserve(qty);   // re-read on every attempt
    }
}

// Edit form across requests: the client sends back the version it saw
@Transactional
public ProductView update(long id, UpdateProduct cmd) {
    Product p = products.findById(id).orElseThrow();
    if (p.getVersion() != cmd.version()) throw new ConcurrentEditException(id);   // -> 409
    p.apply(cmd);
    return ProductView.from(p);
}
```

## Pitfalls & production gotchas

- **Retry outside the transaction.** `@Retryable` must wrap the transactional method (separate proxy, outer order), so each attempt re-reads in a fresh transaction.
- **Ignoring the client's version.** Loading fresh and applying the form's values defeats the purpose; compare the version the user saw.
- **Bulk JPQL updates** don't bump `@Version` unless you write `update versioned Product ...` or set it yourself.
- **Hot rows.** If many requests update the same row (a global counter), optimistic locking turns into a retry storm. Use an atomic SQL update or pessimistic locking.

## Interview angle

> **What problem does optimistic locking solve?** Lost updates from concurrent read-modify-write, without holding database locks.
>
> **How does `@Version` work?** The update includes `where version = ?` and increments it; zero affected rows throws `OptimisticLockException`.
>
> **Optimistic vs pessimistic?** Optimistic for rare conflicts and long user think-time; pessimistic for frequent conflicts on short transactions.

## My notes

<p class="empty">Nothing here yet.</p>
