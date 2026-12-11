---
layout: concept
track: conc
n: 16
slug: synchronizers
title: "Synchronizers: Latch, Semaphore, Barrier & Phaser"
gist: "Ready-made coordination tools: wait for N events, limit concurrency to N, or make N threads meet at a point."
layers: [service]
permalink: /conc/synchronizers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Beyond protecting data, threads often need to coordinate. "Don't start serving until all three caches are loaded." "No more than 10 calls to the partner API at once." "All workers must finish phase one before any starts phase two."

The JDK has a **synchronizer** for each pattern. A **`CountDownLatch`** lets threads wait until a count reaches zero. A **`Semaphore`** hands out a fixed number of permits. A **`CyclicBarrier`** makes a group of threads wait for each other at a point, repeatedly. A **`Phaser`** is a flexible barrier whose number of parties can change.

**Words you'll meet below**

- **`CountDownLatch`**: a one-shot gate that opens when its count reaches zero.
- **`Semaphore`**: a set of permits; `acquire` takes one (waiting if none), `release` returns it.
- **`CyclicBarrier`**: a reusable meeting point for a fixed number of threads.
- **`Phaser`**: a reusable barrier with dynamic registration and multiple phases.
- **`Exchanger`**: a point where two threads swap objects.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Semaphores were invented by Dijkstra in the 1960s and appear in every operating system and concurrency library. The same coordination patterns exist across systems: Kubernetes readiness gates (latch), rate limiters and bulkheads (semaphore), and batch job steps (barrier).

**In this track.** Synchronizers are built on the same primitives as [locks]({{ site.baseurl }}/conc/locks/) and give [happens-before]({{ site.baseurl }}/conc/memory-model/) guarantees. Semaphores are the standard way to limit concurrency with [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) and implement bulkheads from [pool sizing]({{ site.baseurl }}/conc/pool-sizing/).

**Where it shows up.** Bulkheads around slow dependencies, tests waiting for asynchronous work, warm-up before readiness, and parallel batch processing in stages.

</details>

## The idea

- **Latch:** `countDown()` from workers, `await()` (with a timeout) from the waiter. Can't be reset.
- **Semaphore:** `tryAcquire(timeout)` to fail fast instead of blocking; always `release` in `finally`. Permits aren't owned, so any thread can release (a common source of bugs).
- **Barrier:** all parties call `await()`; the last to arrive runs an optional barrier action, then all continue. A thread failing or timing out breaks the barrier for everyone.
- **Phaser:** `register`, `arriveAndAwaitAdvance`, `arriveAndDeregister`; good when the number of workers varies.

## In code

```java
// wait for three caches to load before declaring readiness
CountDownLatch ready = new CountDownLatch(3);
List.of(rates, catalog, rules).forEach(c -> exec.submit(() -> { c.load(); ready.countDown(); }));
if (!ready.await(30, TimeUnit.SECONDS)) throw new IllegalStateException("caches did not load");

// bulkhead: at most 10 concurrent calls to the partner
Semaphore permits = new Semaphore(10);
Quote quote(Shipment s) throws InterruptedException {
    if (!permits.tryAcquire(200, TimeUnit.MILLISECONDS)) throw new ServiceBusyException();
    try { return partner.quote(s); } finally { permits.release(); }
}

// workers process a chunk, then meet; the merge runs once per round
CyclicBarrier barrier = new CyclicBarrier(4, () -> mergeRoundResults());
Runnable worker = () -> {
    for (int round = 0; round < rounds; round++) {
        processChunk(round);
        try { barrier.await(); } catch (InterruptedException | BrokenBarrierException e) { return; }
    }
};
```

## Pitfalls & production gotchas

- **`await()` without a timeout** hangs forever if a worker dies before counting down; count down in `finally`.
- **Releasing a semaphore you didn't acquire** (for example in a `finally` after a failed `tryAcquire`) inflates the permit count.
- **Broken barriers:** one failed party breaks the barrier for all; handle `BrokenBarrierException`.
- **Per-JVM only.** A semaphore of 10 per pod is 10 × replicas across the fleet; size accordingly or use a shared rate limiter.

## Interview angle

> **`CountDownLatch` vs `CyclicBarrier`?** A latch is one-shot and lets waiters wait for events from other threads; a barrier is reusable and makes a group wait for each other.
>
> **How would you limit concurrent calls to a dependency?** A `Semaphore` (with `tryAcquire` and a timeout) as a bulkhead, or a resilience library's bulkhead built on the same idea.
>
> **What's a `Phaser` good for?** Multi-phase work where the number of participating threads changes over time.

## My notes

<p class="empty">Nothing here yet.</p>
