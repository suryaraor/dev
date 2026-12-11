---
layout: concept
track: conc
n: 15
slug: deadlocks
title: "Deadlock, Livelock & Starvation"
gist: "Threads waiting on each other forever, busy but getting nowhere, or never getting a turn; how each happens and how to avoid it."
layers: [service, db]
permalink: /conc/deadlocks/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Thread A holds lock 1 and waits for lock 2. Thread B holds lock 2 and waits for lock 1. Neither will ever proceed: a **deadlock**. The service doesn't crash; it just stops responding on those paths, and requests pile up behind the stuck threads.

Two cousins are just as bad. In a **livelock**, threads keep reacting to each other (both back off, both retry, forever) without making progress. In **starvation**, some thread never gets the resource because others always win. All three are liveness failures: nothing is wrong with the data, but work doesn't get done.

**Words you'll meet below**

- **Deadlock**: a cycle of threads each waiting for a resource held by the next.
- **Coffman conditions**: mutual exclusion, hold and wait, no preemption, circular wait; all four are needed for deadlock.
- **Lock ordering**: always acquiring locks in a single global order, which prevents cycles.
- **Livelock**: threads keep changing state in response to each other without progress.
- **Starvation**: a thread perpetually denied access to a resource.
- **Thread-pool deadlock**: tasks in a pool waiting for other tasks queued in the same, full pool.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Deadlock is a classic operating-systems topic; the same cycle detection appears in databases, which detect deadlocks between transactions and abort one. In terms of [graphs](https://suryarao.in/msds/ds/graphs/), a deadlock is a cycle in the "waits-for" graph.

**In this track.** Deadlocks come from [`synchronized`]({{ site.baseurl }}/conc/synchronized/) and [locks]({{ site.baseurl }}/conc/locks/) acquired in inconsistent orders; `tryLock` with timeouts is a defence. [Thread dumps]({{ site.baseurl }}/jvm/thread-dumps/) detect monitor deadlocks automatically. Bounded [executors]({{ site.baseurl }}/conc/executors/) can deadlock on themselves.

**Where it shows up.** Nested locks in legacy code, database row locks taken in different orders (see [pessimistic locking]({{ site.baseurl }}/jpa/pessimistic-locking/)), connection pools exhausted by code that needs two connections at once (see [`REQUIRES_NEW`]({{ site.baseurl }}/jpa/tx-propagation/)), and tasks that wait on subtasks in the same pool.

</details>

## The idea

Prevention, most to least effective:

- **Hold fewer locks:** avoid nested locking; don't call unknown code (callbacks, listeners) while holding a lock.
- **Global lock order:** for example by account id, always lock the lower id first.
- **Timeouts:** `tryLock(timeout)` and database lock timeouts turn a permanent hang into a retryable error.
- **Separate pools** for tasks that wait on other tasks, or use [structured concurrency]({{ site.baseurl }}/conc/structured-concurrency/) with virtual threads.
- **Livelock:** add randomised backoff (jitter) to retries.
- **Starvation:** fair locks or queues when it's proven to matter; avoid priorities.

## In code

```java
// deadlock-prone: transfer(a, b) and transfer(b, a) at the same time
void transfer(Account from, Account to, BigDecimal amt) {
    synchronized (from) { synchronized (to) { move(from, to, amt); } }
}

// fixed with a global order
void transfer(Account from, Account to, BigDecimal amt) {
    Account first = from.id() < to.id() ? from : to;
    Account second = first == from ? to : from;
    synchronized (first) { synchronized (second) { move(from, to, amt); } }
}

// pool self-deadlock: 4 threads, each waits for a subtask queued behind it
ExecutorService pool = Executors.newFixedThreadPool(4);
pool.submit(() -> pool.submit(this::subtask).get());     // x4 and every thread waits forever
```

```text
Found one Java-level deadlock:
"pool-1-thread-2": waiting to lock monitor 0x... (object Account@1a2b), which is held by "pool-1-thread-1"
"pool-1-thread-1": waiting to lock monitor 0x... (object Account@3c4d), which is held by "pool-1-thread-2"
```

## Pitfalls & production gotchas

- **Database deadlocks** across services: two code paths updating the same two tables in different orders. Order updates consistently and retry on deadlock errors.
- **Connection-pool deadlocks:** each request needs two connections (outer transaction plus `REQUIRES_NEW`), every connection is held by a request waiting for a second one.
- **Callbacks under lock:** a listener you call while holding a lock calls back into your object from another thread.
- **Detection without recovery.** The JVM reports monitor deadlocks in thread dumps but can't break them; only a restart helps, so prevent them.

## Interview angle

> **What four conditions are needed for deadlock?** Mutual exclusion, hold and wait, no preemption, and circular wait; break any one to prevent it.
>
> **How do you prevent deadlocks in practice?** Consistent lock ordering, minimal nested locking, timeouts, and not calling foreign code under a lock.
>
> **Deadlock vs livelock?** Deadlocked threads are blocked; livelocked threads keep running and responding to each other without progress.

## My notes

<p class="empty">Nothing here yet.</p>
