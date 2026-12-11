---
layout: concept
track: conc
n: 6
slug: atomics
title: "Atomics, CAS & LongAdder"
gist: "Lock-free updates of single variables using compare-and-swap, plus striped counters for heavy contention."
layers: [service]
permalink: /conc/atomics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Sometimes you just need a thread-safe counter, flag or reference. A full lock is overkill. The **atomic** classes (`AtomicInteger`, `AtomicLong`, `AtomicReference`) update a single variable safely without locking, using a CPU instruction called **compare-and-swap** (CAS): "set it to the new value only if it's still the old value I read".

If another thread changed it in between, CAS fails and the operation retries. This is very fast when contention is low. When many threads hammer the same counter, **`LongAdder`** spreads the updates over several cells and adds them up on read, which scales much better.

**Words you'll meet below**

- **CAS (compare-and-swap)**: atomically set a value only if it still equals an expected value.
- **Lock-free**: at least one thread always makes progress; no thread blocks holding a lock.
- **`AtomicReference`**: atomic updates of an object reference.
- **`updateAndGet` / `accumulateAndGet`**: apply a function atomically, retrying on conflict.
- **`LongAdder`**: a counter striped across cells for low contention.
- **ABA problem**: a value changes from A to B and back to A, fooling a CAS check.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** CAS is the hardware primitive behind most lock-free data structures in every language, and the same idea as [optimistic locking]({{ site.baseurl }}/jpa/optimistic-locking/) with a version column, or conditional writes in DynamoDB: read, compute, write only if unchanged.

**In this track.** Atomics fix single-variable [races]({{ site.baseurl }}/conc/race-conditions/) without the cost of [locks]({{ site.baseurl }}/conc/locks/) and carry [volatile]({{ site.baseurl }}/conc/memory-model/) semantics. [Concurrent collections]({{ site.baseurl }}/conc/concurrent-collections/) are built on CAS internally.

**Where it shows up.** Request counters and metrics (Micrometer uses `LongAdder`-style counters), id generators, "initialised once" flags, swapping in new configuration snapshots, and rate limiters.

</details>

## The idea

- `AtomicLong.incrementAndGet()`, `compareAndSet(expected, next)`, `updateAndGet(fn)`.
- **The function passed to `updateAndGet` may run more than once** under contention, so it must be side-effect-free.
- **`LongAdder`** for counters that are updated far more often than read; `sum()` isn't an atomic snapshot, which is fine for metrics.
- **`AtomicReference` with immutable values** lets you update several fields together: build a new immutable object and CAS the reference.
- `AtomicStampedReference` solves ABA when it matters (rare in Java thanks to GC).
- `VarHandle` gives the same operations on ordinary fields for library code.

## In code

```java
private final AtomicLong nextId = new AtomicLong();
long newId() { return nextId.incrementAndGet(); }

private final LongAdder hits = new LongAdder();
void onRequest() { hits.increment(); }

// update two values together: CAS on an immutable record
record Window(long start, int count) { }
private final AtomicReference<Window> window = new AtomicReference<>(new Window(now(), 0));

boolean tryAcquire(int limit) {                          // a tiny fixed-window rate limiter
    while (true) {
        Window w = window.get();
        long t = now();
        Window next = (t - w.start() >= 1000) ? new Window(t, 1) : new Window(w.start(), w.count() + 1);
        if (next.count() > limit) return false;
        if (window.compareAndSet(w, next)) return true;  // retry if someone else updated first
    }
}

private final AtomicBoolean started = new AtomicBoolean();
void startOnce() { if (started.compareAndSet(false, true)) bootstrap(); }
```

## Pitfalls & production gotchas

- **Two atomics aren't atomic together.** Updating `AtomicLong a` then `AtomicLong b` can be observed half-done; combine them in one immutable object.
- **Side effects in `updateAndGet` functions** run multiple times under contention.
- **Busy CAS loops** under heavy contention burn CPU; `LongAdder` or a lock may be better.
- **Atomics are per-JVM.** Across instances, use the database or a shared store.

## Interview angle

> **How does `AtomicInteger.incrementAndGet` work without a lock?** A CAS loop: read, compute, compare-and-swap, retry if another thread changed the value.
>
> **`AtomicLong` vs `LongAdder`?** `AtomicLong` is a single CAS variable, precise and fast at low contention; `LongAdder` stripes updates and scales under heavy contention, with a slightly fuzzy `sum()`.
>
> **What is the ABA problem?** A CAS succeeds because the value returned to what it was, even though it changed in between.

## My notes

<p class="empty">Nothing here yet.</p>
