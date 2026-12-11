---
layout: concept
track: jpa
n: 15
slug: pessimistic-locking
title: "Pessimistic Locking"
gist: "Lock the rows you read with SELECT ... FOR UPDATE so no one else can change them until you commit."
layers: [repository, db]
permalink: /jpa/pessimistic-locking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Sometimes conflicts aren't rare. A popular concert's seat inventory, a bank account hit by many payments at once, a queue of jobs that several workers pull from. With optimistic locking, most attempts would fail and retry.

**Pessimistic locking** takes the lock up front. When you read the row, the database locks it (`SELECT ... FOR UPDATE`), and anyone else who wants to change it waits until your transaction ends. It's simple and correct, but waiting costs throughput, and locks taken in different orders can **deadlock**.

**Words you'll meet below**

- **Row lock**: a database lock on specific rows, held until the transaction ends.
- **`SELECT ... FOR UPDATE`**: read rows and lock them for writing.
- **`PESSIMISTIC_WRITE` / `PESSIMISTIC_READ`**: JPA's exclusive and shared lock modes.
- **Lock timeout**: how long to wait for a lock before giving up.
- **`SKIP LOCKED`**: skip rows other transactions have locked, the basis of a database-backed job queue.
- **Deadlock**: two transactions each waiting for a lock the other holds.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Pessimistic locking is the database version of a mutex (a `synchronized` block or `ReentrantLock` in Java). The trade-offs are the same: simple reasoning, but contention and deadlocks. At larger scale teams move to queues, partitioning or single-writer designs to avoid hot locks altogether.

**In this track.** It's the alternative to [optimistic locking]({{ site.baseurl }}/jpa/optimistic-locking/) when conflicts are frequent, and it only works inside a [transaction]({{ site.baseurl }}/boot/transactional/) because locks end at commit. Isolation levels from [propagation & isolation]({{ site.baseurl }}/jpa/tx-propagation/) affect which locks the database takes on its own.

**Where it shows up.** Seat and inventory reservation, balance updates, sequence-like counters, and "outbox" or job tables processed by many workers in parallel.

</details>

## The idea

- `@Lock(LockModeType.PESSIMISTIC_WRITE)` on a repository method adds `FOR UPDATE` (on PostgreSQL; `FOR NO KEY UPDATE` is used in some Hibernate dialect cases).
- Set a **lock timeout** (`jakarta.persistence.lock.timeout`); `0` means `NOWAIT`, and `-2` means `SKIP LOCKED` in Hibernate.
- Keep locking transactions **short**, and acquire locks in a consistent order (for example by id) to avoid deadlocks.
- Often you don't need a lock at all: an atomic `update product set stock = stock - 1 where id = ? and stock > 0` does the check and the write in one statement.

## In code

```java
public interface SeatRepository extends JpaRepository<Seat, Long> {

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @QueryHints(@QueryHint(name = "jakarta.persistence.lock.timeout", value = "3000"))
    @Query("select s from Seat s where s.show.id = :showId and s.code = :code")
    Optional<Seat> lockSeat(long showId, String code);

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @QueryHints(@QueryHint(name = "jakarta.persistence.lock.timeout", value = "-2"))   // SKIP LOCKED
    List<Job> findTop10ByStatusOrderByIdAsc(JobStatus status);
}

@Transactional
public void book(long showId, String code, long customerId) {
    Seat seat = seats.lockSeat(showId, code).orElseThrow();   // other bookers wait here
    if (seat.isTaken()) throw new SeatTakenException(code);
    seat.assignTo(customerId);
}                                                            // commit releases the lock
```

The lock-free alternative for counters:

```java
@Modifying
@Query("update Product p set p.stock = p.stock - :qty where p.id = :id and p.stock >= :qty")
int reserve(long id, int qty);          // 0 rows -> out of stock, no lock held across round trips
```

## Pitfalls & production gotchas

- **Locks held across slow work.** An HTTP call inside a locking transaction makes everyone else wait on the network.
- **Deadlocks.** Locking A then B in one place and B then A in another. Lock in a consistent order and retry on `CannotAcquireLockException`.
- **No timeout.** Waiting forever for a lock blocks a request thread and a connection.
- **Lock outside a transaction.** Without an active transaction the lock is released immediately (or JPA throws `TransactionRequiredException`).
- **Locking with pagination or joins** can lock more rows than you meant; check the SQL.

## Interview angle

> **When would you choose pessimistic over optimistic locking?** When conflicts are frequent and transactions are short, so waiting is cheaper than retrying.
>
> **What does `SKIP LOCKED` give you?** Multiple workers can claim different rows from the same table without blocking each other: a work queue in the database.
>
> **How do you avoid deadlocks?** Consistent lock order, short transactions, lock timeouts and retries.

## My notes

<p class="empty">Nothing here yet.</p>
