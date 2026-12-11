---
layout: concept
track: conc
n: 18
slug: thread-safe-design
title: "Designing Thread-Safe Code"
gist: "The best concurrency control is not needing any: stateless services, immutable data, confinement, then well-chosen concurrent tools."
layers: [service]
permalink: /conc/thread-safe-design/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Locks, atomics and concurrent collections are useful, but every one you add is something to get right and something that can contend. The most reliable concurrent code avoids the problem: it **doesn't share mutable state** between threads.

That's achievable more often than you'd think, especially in a Spring application. Services are stateless singletons that work only on their parameters and local variables. Data passed around is immutable. Request-specific state lives in request-scoped objects or on the stack. Shared state, where truly needed, sits behind one well-chosen tool, or in the database, which is designed for concurrent access.

**Words you'll meet below**

- **Stateless**: holding no mutable fields; behaviour depends only on inputs.
- **Thread confinement**: data accessed by only one thread, so no synchronisation is needed.
- **Stack confinement**: data held only in local variables.
- **Immutable sharing**: sharing objects that can't change.
- **Thread-safe class**: a class that behaves correctly when used from multiple threads with no extra synchronisation by callers.
- **Guarded by**: documenting which lock protects which state (`@GuardedBy`).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Don't communicate by sharing memory; share memory by communicating" (Go's motto) and actor systems (Erlang, Akka) are both strategies for avoiding shared mutable state. Functional programming's immutability serves the same goal. *Java Concurrency in Practice* remains the classic reference for these design rules.

**In this track.** This page ties the track together: prefer [immutability]({{ site.baseurl }}/java/immutability/) and confinement, then [concurrent collections]({{ site.baseurl }}/conc/concurrent-collections/) and [atomics]({{ site.baseurl }}/conc/atomics/), and only then hand-written [locks]({{ site.baseurl }}/conc/locks/). [Scoped values]({{ site.baseurl }}/conc/scoped-values/) and [producer-consumer]({{ site.baseurl }}/conc/producer-consumer/) are confinement patterns.

**Where it shows up.** Every singleton Spring bean (see [bean scopes]({{ site.baseurl }}/boot/bean-lifecycle/)), shared caches, scheduled jobs updating in-memory state, and code reviews where a mutable field on a `@Service` should raise a flag.

</details>

## The idea

A checklist, in order of preference:

1. **Stateless:** no mutable fields in services; everything a request needs is in parameters and locals.
2. **Immutable:** records and unmodifiable collections for anything shared; replace snapshots atomically (a `volatile` or `AtomicReference` holding an immutable object).
3. **Confined:** request-scoped beans, local variables, a single-threaded consumer owning its state.
4. **Delegate** to a thread-safe component: `ConcurrentHashMap`, Caffeine, the database.
5. **Synchronise** explicitly, with a small critical section, documented with which lock guards which state.

And remember: in-memory state is per instance. Anything that must be consistent across replicas belongs in a shared store.

## In code

```java
// red flag in review: mutable state in a singleton
@Service
class ReportService {
    private List<Row> rows = new ArrayList<>();        // shared by every request thread!
    Report build(Query q) { rows.clear(); rows.addAll(load(q)); return summarise(rows); }
}

// stateless: everything on the stack
@Service
class ReportService {
    Report build(Query q) {
        List<Row> rows = load(q);                      // local, confined to this call
        return summarise(rows);
    }
}

// shared, read-mostly config: immutable snapshot swapped atomically
@Component
class FeatureFlags {
    private volatile Map<String, Boolean> flags = Map.of();
    boolean enabled(String f) { return flags.getOrDefault(f, false); }
    @Scheduled(fixedDelay = 30_000)
    void refresh() { flags = Map.copyOf(source.fetch()); }
}
```

## Pitfalls & production gotchas

- **"It's a singleton, so I'll cache the last result in a field"**: a race between concurrent requests.
- **Assuming one instance.** Correct in-memory synchronisation means nothing once you run three pods.
- **Partially thread-safe classes** where some methods lock and others don't.
- **Publishing mutable objects** from a "thread-safe" container lets callers mutate them without locks.
- **Over-synchronising** everything "to be safe" serialises the app and invites deadlocks.

## Interview angle

> **How do you make a Spring service thread-safe?** Keep it stateless: no mutable instance fields; use parameters, locals, immutable data, and thread-safe components for shared state.
>
> **What is thread confinement?** Ensuring data is only ever accessed by one thread (locals, request scope, a single owner thread), so it needs no synchronisation.
>
> **What's your order of preference for handling shared state?** Avoid it, make it immutable, confine it, delegate to a thread-safe component, and only then lock.

## My notes

<p class="empty">Nothing here yet.</p>
