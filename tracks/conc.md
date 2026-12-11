---
layout: track
slug: conc
title: "Concurrency & Virtual Threads"
permalink: /conc/
---

## Why this track

Every Spring Boot service is a concurrent program, whether or not its authors think of it that way: hundreds of request threads share the same singleton beans, caches and connection pools. Most concurrency bugs come from that sharing, and most outages from pools and queues that weren't bounded. This track goes from threads and the memory model, through locks, atomics and concurrent collections, to executors, backpressure, `CompletableFuture`, and Java 21's virtual threads, structured concurrency and scoped values.

### At a glance

| | |
|---|---|
| Version | Java 21; structured concurrency and scoped values shown with the Java 25 API |
| Prerequisites | [Modern Java](../java/), especially lambdas and immutability |
| The one-sentence summary | Don't share mutable state; when you must, use the highest-level tool that fits, and bound everything |

### Track map

**1 · Foundations**: [Threads](threads/) · [Race conditions & atomicity](race-conditions/) · [The memory model & volatile](memory-model/)

**2 · Protecting shared state**: [synchronized & monitors](synchronized/) · [Explicit locks](locks/) · [Atomics & CAS](atomics/) · [Concurrent collections](concurrent-collections/)

**3 · Running tasks**: [Executors & thread pools](executors/) · [Pool sizing & backpressure](pool-sizing/) · [CompletableFuture](completable-future/) · [Fork/join & parallel streams](fork-join/)

**4 · Java 21 and beyond**: [Virtual threads](virtual-threads/) · [Structured concurrency](structured-concurrency/) · [ThreadLocal & scoped values](scoped-values/)

**5 · Coordination & failure**: [Deadlock, livelock & starvation](deadlocks/) · [Synchronizers](synchronizers/) · [Producer-consumer](producer-consumer/)

**6 · Putting it together**: [Designing thread-safe code](thread-safe-design/) · [Reactive programming](reactive/) · [Testing concurrent code](testing-concurrency/)

## My notes

<p class="empty">Nothing here yet.</p>
