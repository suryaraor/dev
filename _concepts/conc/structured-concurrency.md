---
layout: concept
track: conc
n: 13
slug: structured-concurrency
title: "Structured Concurrency"
gist: "Treat a group of concurrent subtasks as one unit with one lifetime: if one fails, cancel the rest; nothing outlives its scope."
layers: [service]
permalink: /conc/structured-concurrency/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When a request fans out to three services in parallel, several things can go wrong. One call fails, but the other two keep running and waste resources. The request is cancelled, but its subtasks keep going in the background. A thread dump shows dozens of threads with no clue which request they belong to.

**Structured concurrency** applies the idea of code blocks to threads: subtasks are started inside a **scope**, and the scope doesn't end until they all finish. If one fails, the others are cancelled; if the parent is interrupted, so are the children. Concurrent code becomes as easy to reason about as sequential code.

**Words you'll meet below**

- **`StructuredTaskScope`**: the Java API for running subtasks within a scope (preview in 21 to 24, redesigned in 25).
- **Fork**: start a subtask in the scope.
- **Join**: wait for subtasks according to the scope's policy.
- **Shutdown on failure / on success**: cancel remaining subtasks when one fails / when one succeeds.
- **Orphaned task**: a background task that outlives the operation that started it.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The idea comes from Martin Sústrik and Nathaniel Smith's "Notes on structured concurrency" (Python's Trio) and is now in Kotlin coroutines, Swift's task groups and Python's `asyncio.TaskGroup`. Like structured programming replaced `goto`, it replaces free-floating threads and futures.

**In this track.** It pairs with [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) (cheap subtasks) and [scoped values]({{ site.baseurl }}/conc/scoped-values/) (inherited context), and is a cleaner alternative to [`CompletableFuture`]({{ site.baseurl }}/conc/completable-future/) fan-out. Cancellation relies on [interruption]({{ site.baseurl }}/conc/threads/).

**Where it shows up.** Aggregation endpoints (a product page assembling price, stock and reviews), "first answer wins" queries to replicas, and any fan-out where you want errors and cancellation handled correctly. It's a preview API: fine to learn and prototype, not yet for production.

</details>

## The idea

- Open a scope with try-with-resources, `fork` subtasks, `join`, then read results. Leaving the block guarantees all subtasks are done.
- **All must succeed** (the default policy in the Java 25 API): the first failure cancels the others and `join` throws.
- **First success wins** (`Joiner.anySuccessfulResultOrThrow()`): useful for hedged requests to replicas.
- Subtasks run on virtual threads by default and inherit scoped values.
- Thread dumps show the task hierarchy, so you can see which request owns which threads.
- Requires `--enable-preview`; the API changed between Java 21 and 25, so check your version's javadoc.

## In code

```java
// Java 25 preview API
record ProductPage(Price price, Stock stock, List<Review> reviews) { }

ProductPage page(String sku) throws InterruptedException {
    try (var scope = StructuredTaskScope.open()) {               // all must succeed
        var price   = scope.fork(() -> pricing.price(sku));
        var stock   = scope.fork(() -> inventory.stock(sku));
        var reviews = scope.fork(() -> reviewsClient.top(sku, 5));
        scope.join();                                             // throws if any failed; others cancelled
        return new ProductPage(price.get(), stock.get(), reviews.get());
    }
}

// first successful replica wins
String lookup(String key) throws InterruptedException {
    try (var scope = StructuredTaskScope.open(StructuredTaskScope.Joiner.<String>anySuccessfulResultOrThrow())) {
        replicas.forEach(r -> scope.fork(() -> r.get(key)));
        return scope.join();
    }
}
```

## Pitfalls & production gotchas

- **Preview status.** The API changed significantly between releases; don't build production code on it without a plan to update.
- **Subtasks ignoring interruption** can't be cancelled; blocking calls must respond to interrupts (most JDK I/O on virtual threads does).
- **Shared mutable state between subtasks** still needs care; return values instead.
- **Timeouts** belong on the scope (a joiner or configuration with a deadline) or on each call.

## Interview angle

> **What is structured concurrency?** Concurrent subtasks confined to a lexical scope that waits for them, propagates failure and cancellation, and never leaks tasks.
>
> **How does it improve on `CompletableFuture.allOf`?** Automatic cancellation of siblings on failure, cancellation propagation from the parent, no orphaned tasks, and clearer thread dumps.
>
> **Why is it a natural fit for virtual threads?** Forking a subtask per call is only reasonable when threads are cheap.

## My notes

<p class="empty">Nothing here yet.</p>
