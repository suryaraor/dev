---
layout: concept
track: conc
n: 10
slug: completable-future
title: "CompletableFuture & Async Composition"
gist: "Chain, combine and handle errors in asynchronous steps without blocking, and always say which executor runs them."
layers: [service]
permalink: /conc/completable-future/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A plain `Future` can only tell you "done or not" and make you wait with `get()`. Real workflows are more like: fetch the customer and their orders in parallel, then compute a discount, then call the pricing service, and if anything fails, fall back to a default. Writing that with blocking `get()` calls wastes threads and gets messy.

**`CompletableFuture`** lets you describe the workflow as a chain: `thenApply` to transform, `thenCompose` to call the next async step, `thenCombine` to join two results, `exceptionally` to recover. Each step runs when the previous one completes.

**Words you'll meet below**

- **`CompletableFuture<T>`**: a future you can complete and compose.
- **`supplyAsync` / `runAsync`**: start an async task, optionally on a given executor.
- **`thenApply` / `thenCompose`**: transform the result / chain another async call (like `map` / `flatMap`).
- **`thenCombine` / `allOf`**: join two futures / wait for many.
- **`exceptionally` / `handle`**: recover from failure / handle success and failure together.
- **`orTimeout` / `completeOnTimeout`**: fail or default after a deadline (Java 9).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Futures and promises exist in every async ecosystem: JavaScript `Promise`, C# `Task`, Scala `Future`. JavaScript and C# later added `async/await` to make them read like normal code. Java instead made blocking cheap with [virtual threads]({{ site.baseurl }}/conc/virtual-threads/), which often lets you write straightforward blocking code instead of future chains.

**In this track.** Futures run on [executors]({{ site.baseurl }}/conc/executors/) (the common [fork-join pool]({{ site.baseurl }}/conc/fork-join/) by default, which is a trap). [Structured concurrency]({{ site.baseurl }}/conc/structured-concurrency/) is the newer, simpler way to fan out and join.

**Where it shows up.** `@Async` methods returning `CompletableFuture` (see [async & scheduling]({{ site.baseurl }}/boot/async-scheduling/)), aggregating calls to several services, and older reactive-ish code written before virtual threads.

</details>

## The idea

- **Always pass an executor** to `supplyAsync` and the `*Async` variants; the default common pool is shared JVM-wide and sized for CPU work.
- `thenApply` vs `thenCompose`: use `thenCompose` when the function itself returns a `CompletableFuture`, to avoid nesting.
- `allOf(...)` returns `CompletableFuture<Void>`; read each result with `join()` afterwards.
- Exceptions are wrapped in `CompletionException`; unwrap `getCause()` when handling.
- Add **timeouts** to every remote call chain (`orTimeout`).
- `join()` (unchecked) vs `get()` (checked exceptions, timeouts available).

## In code

```java
ExecutorService io = Executors.newVirtualThreadPerTaskExecutor();

CompletableFuture<Customer> customer = CompletableFuture.supplyAsync(() -> customers.get(id), io);
CompletableFuture<List<Order>> orders = CompletableFuture.supplyAsync(() -> orderClient.recent(id), io)
        .orTimeout(2, TimeUnit.SECONDS)
        .exceptionally(ex -> List.of());                         // degrade gracefully

CompletableFuture<Offer> offer = customer
        .thenCombine(orders, (c, os) -> new Profile(c, os))
        .thenCompose(p -> CompletableFuture.supplyAsync(() -> pricing.offerFor(p), io))
        .handle((o, ex) -> ex == null ? o : Offer.none());

Offer result = offer.join();

// wait for many
List<CompletableFuture<Quote>> quotes = carriers.stream()
        .map(c -> CompletableFuture.supplyAsync(() -> c.quote(s), io).completeOnTimeout(Quote.unavailable(c), 3, TimeUnit.SECONDS))
        .toList();
CompletableFuture.allOf(quotes.toArray(CompletableFuture[]::new)).join();
List<Quote> all = quotes.stream().map(CompletableFuture::join).toList();
```

## Pitfalls & production gotchas

- **The common pool for I/O.** Blocking calls on `ForkJoinPool.commonPool()` starve parallel streams and every other user of it.
- **Swallowed failures.** A future nobody joins fails silently.
- **No cancellation propagation.** Cancelling a dependent future doesn't stop the underlying task.
- **Callback spaghetti.** Long chains with nested lambdas are hard to read and debug; with virtual threads, plain sequential code or structured concurrency is often clearer.
- **Lost context** (MDC, security, transactions) on other threads.

## Interview angle

> **`thenApply` vs `thenCompose`?** `thenApply` maps the result with a normal function; `thenCompose` chains a function that returns another future, flattening it.
>
> **Why pass your own executor?** The default common pool is shared and sized for CPU-bound work; blocking I/O there starves other tasks.
>
> **How do you handle errors in a chain?** `exceptionally`, `handle` or `whenComplete`, remembering exceptions arrive wrapped in `CompletionException`.

## My notes

<p class="empty">Nothing here yet.</p>
