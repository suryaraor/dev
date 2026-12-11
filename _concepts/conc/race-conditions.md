---
layout: concept
track: conc
n: 2
slug: race-conditions
title: "Race Conditions & Atomicity"
gist: "When threads share mutable state, unsynchronised read-modify-write and check-then-act sequences give wrong answers some of the time."
layers: [service]
permalink: /conc/race-conditions/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Two threads each add 1 to a counter that holds 10. You'd expect 12. Sometimes you get 11. `count++` looks like one step, but it's three: read the value, add one, write it back. If both threads read 10 before either writes, one update is lost. That's a **race condition**: the result depends on the timing of threads.

Races are the most common concurrency bug and the hardest to reproduce: they may happen once in a million runs, only under load, only in production. The cure is to make the critical steps **atomic** (indivisible), or to avoid sharing mutable state in the first place.

**Words you'll meet below**

- **Race condition**: correctness depends on the relative timing of threads.
- **Data race**: two threads access the same variable without synchronisation, at least one writing.
- **Atomic operation**: an operation that happens all at once from other threads' point of view.
- **Read-modify-write**: reading a value, changing it and writing it back (`count++`).
- **Check-then-act**: deciding based on a check that may be stale by the time you act (`if (!map.containsKey(k)) map.put(k, v)`).
- **Critical section**: code that must not run in more than one thread at a time.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The same bug exists at every scale: two threads updating a field, two transactions updating a row (the [lost update]({{ site.baseurl }}/jpa/optimistic-locking/)), two services updating a record. The tools differ (locks, atomics, transactions, conditional writes) but the shape is the same.

**In this track.** Fixes come from [`synchronized`]({{ site.baseurl }}/conc/synchronized/), [locks]({{ site.baseurl }}/conc/locks/), [atomics]({{ site.baseurl }}/conc/atomics/) and [concurrent collections]({{ site.baseurl }}/conc/concurrent-collections/); the deeper "why" is the [memory model]({{ site.baseurl }}/conc/memory-model/). The best fix is often [design]({{ site.baseurl }}/conc/thread-safe-design/): no shared mutable state.

**Where it shows up.** Mutable fields in singleton Spring beans, lazy initialisation, in-memory counters and caches, and "it only fails under load" bugs.

</details>

## The idea

Two classic patterns:

1. **Read-modify-write:** `count++`, `balance = balance - amount`, `list.add` on a non-thread-safe list.
2. **Check-then-act:** `if (cache.get(k) == null) cache.put(k, compute(k))` (two threads both compute and one overwrites), lazy singletons, "if file doesn't exist, create it".

Fixes, from best to worst fit:

- Don't share: confine data to one thread, or use immutable values.
- Use an atomic API that does the whole operation: `AtomicLong.incrementAndGet`, `ConcurrentHashMap.computeIfAbsent`, `merge`.
- Lock around the critical section (`synchronized` or `ReentrantLock`), keeping it short.

## In code

```java
// broken: lost updates under load
@Service
class Stats {
    private long requests;                       // shared by every request thread
    void hit() { requests++; }
}

// fixed
@Service
class Stats {
    private final LongAdder requests = new LongAdder();
    void hit() { requests.increment(); }
    long total() { return requests.sum(); }
}

// broken check-then-act
if (!sessions.containsKey(id)) sessions.put(id, newSession(id));
// fixed: one atomic operation
Session s = sessions.computeIfAbsent(id, this::newSession);   // sessions is a ConcurrentHashMap
```

## Pitfalls & production gotchas

- **"Thread-safe class" doesn't mean thread-safe code.** Two calls to a `ConcurrentHashMap` (`containsKey` then `put`) aren't atomic together.
- **`volatile` doesn't make `count++` atomic**; it only gives visibility.
- **Tests that pass** don't prove absence of races; races show up under load and on many cores. Use stress tests and tools like jcstress (see [testing concurrent code]({{ site.baseurl }}/conc/testing-concurrency/)).
- **Singleton beans with mutable fields** are shared by every request thread.

## Interview angle

> **What is a race condition? Give an example.** A result that depends on thread timing; `count++` from two threads losing an increment.
>
> **Is `volatile int count; count++` thread-safe?** No: `volatile` gives visibility but not atomicity of the read-modify-write.
>
> **How do you fix check-then-act on a map?** Use an atomic operation like `computeIfAbsent` or `putIfAbsent` on a `ConcurrentHashMap`.

## My notes

<p class="empty">Nothing here yet.</p>
