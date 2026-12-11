---
layout: concept
track: conc
n: 5
slug: locks
title: "Explicit Locks: ReentrantLock, ReadWriteLock & StampedLock"
gist: "Locks with timeouts, interruptibility, fairness, separate conditions and read/write separation, when synchronized isn't enough."
layers: [service]
permalink: /conc/locks/
---

<div class="intro" markdown="1">

**New to this? Start here.**

`synchronized` is easy, but it can't do some things you sometimes need: give up after waiting two seconds, be interrupted while waiting, let many readers in at once while writers wait, or have separate "not full" and "not empty" conditions.

The `java.util.concurrent.locks` package provides **explicit locks** for those cases. `ReentrantLock` is a more flexible `synchronized`; `ReentrantReadWriteLock` lets readers share while writers get exclusive access; `StampedLock` adds a very cheap optimistic read. The price is that you must unlock yourself, always in a `finally` block.

**Words you'll meet below**

- **`ReentrantLock`**: an explicit mutual-exclusion lock that a thread can acquire repeatedly.
- **`tryLock`**: acquire the lock only if available, optionally waiting up to a timeout.
- **`Condition`**: a wait set tied to a lock, with `await` and `signal`.
- **Read-write lock**: many concurrent readers or one writer.
- **Fair lock**: grants the lock in arrival order, at a throughput cost.
- **Optimistic read**: read without locking, then validate nothing changed (`StampedLock`).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Explicit locks (Doug Lea's `java.util.concurrent`, Java 5) gave Java the same toolbox as POSIX threads and C#'s `Monitor` and `ReaderWriterLockSlim`. The optimistic read idea mirrors [optimistic locking]({{ site.baseurl }}/jpa/optimistic-locking/) in databases: assume no conflict, verify afterwards.

**In this track.** Locks are the flexible version of [`synchronized`]({{ site.baseurl }}/conc/synchronized/) and give the same [memory-model]({{ site.baseurl }}/conc/memory-model/) guarantees. `tryLock` with timeouts is a tool against [deadlocks]({{ site.baseurl }}/conc/deadlocks/). For single variables, [atomics]({{ site.baseurl }}/conc/atomics/) are lighter.

**Where it shows up.** Code run on [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) (Java 21), caches with many readers and rare refreshes, rate limiters, and anywhere you need to time out instead of waiting forever.

</details>

## The idea

- Always `lock()` before `try` and `unlock()` in `finally`.
- `tryLock(timeout)` lets you fail fast or back off instead of waiting forever; `lockInterruptibly()` lets a waiting thread be cancelled.
- **Read-write locks** pay off only when reads greatly outnumber writes and reads take long enough; otherwise a plain lock is faster.
- **`StampedLock`** is not reentrant and has no conditions; use its optimistic read for tiny, hot read paths.
- Fairness reduces throughput; use it only when starvation is a proven problem.

## In code

```java
private final ReentrantLock lock = new ReentrantLock();

public void transfer(Account from, Account to, BigDecimal amount) throws InterruptedException {
    if (!lock.tryLock(2, TimeUnit.SECONDS)) throw new BusyException("try again");
    try {
        from.withdraw(amount);
        to.deposit(amount);
    } finally {
        lock.unlock();
    }
}

// read-mostly cache
private final ReadWriteLock rw = new ReentrantReadWriteLock();
private final Map<String, Rule> rules = new HashMap<>();
Rule rule(String k) { rw.readLock().lock(); try { return rules.get(k); } finally { rw.readLock().unlock(); } }
void reload(Map<String, Rule> fresh) {
    rw.writeLock().lock();
    try { rules.clear(); rules.putAll(fresh); } finally { rw.writeLock().unlock(); }
}

// optimistic read with StampedLock
private final StampedLock sl = new StampedLock();
private double x, y;
double distance() {
    long stamp = sl.tryOptimisticRead();
    double cx = x, cy = y;
    if (!sl.validate(stamp)) {                       // a write happened: fall back to a real read lock
        stamp = sl.readLock();
        try { cx = x; cy = y; } finally { sl.unlockRead(stamp); }
    }
    return Math.hypot(cx, cy);
}
```

## Pitfalls & production gotchas

- **Forgetting `unlock()`** (or putting `lock()` inside the `try`) leaks the lock forever.
- **Read-write lock upgrade** (holding the read lock, then taking the write lock) deadlocks; release first.
- **Locks don't span JVMs.** With several pods, an in-memory lock protects nothing across instances; use the database ([pessimistic locking]({{ site.baseurl }}/jpa/pessimistic-locking/)) or a distributed lock.
- **Often a simpler design wins:** swapping in an immutable snapshot through a `volatile` field beats a read-write lock for config-style data.

## Interview angle

> **When would you use `ReentrantLock` over `synchronized`?** When you need `tryLock` with a timeout, interruptible waits, fairness or multiple conditions.
>
> **When does a read-write lock help?** Many long reads and few writes; for short critical sections its overhead can make it slower than a plain lock.
>
> **What is `StampedLock`'s optimistic read?** Read without locking, then validate the stamp; retry under a real lock if a write intervened.

## My notes

<p class="empty">Nothing here yet.</p>
