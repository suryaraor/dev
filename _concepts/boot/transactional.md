---
layout: concept
track: boot
n: 8
slug: transactional
title: "\"@Transactional Boundaries\""
gist: "A declarative transaction wraps a service method so its database work commits together or rolls back together."
layers: [service, repository]
permalink: /boot/transactional/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Transferring money means two updates: subtract from one account, add to another. If the application crashes between them, money vanishes. A **transaction** groups the two so that either both happen or neither does.

In Spring you rarely write `begin` and `commit` yourself. You put `@Transactional` on a service method, and Spring starts a transaction when the method is entered and commits it when the method returns. If the method throws an unchecked exception, Spring rolls everything back.

**Words you'll meet below**

- **Transaction**: a unit of work that commits or rolls back as a whole.
- **Commit / rollback**: make the changes permanent / undo them.
- **ACID**: atomicity, consistency, isolation, durability, the guarantees a database transaction gives.
- **Transaction boundary**: where a transaction starts and ends; in Spring, usually a service method.
- **`PlatformTransactionManager`**: the Spring interface that actually begins and ends transactions (JPA, JDBC, JTA).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Transactions are a database idea from the 1970s (System R). Declarative transactions, where you mark a boundary and the container manages it, came from EJB and were made lightweight by Spring. Inside one database they are the strongest correctness tool you have; across services they stop working, which is why distributed systems use sagas and the outbox pattern instead.

**In this track.** `@Transactional` is an [AOP proxy]({{ site.baseurl }}/boot/aop-proxies/), so every proxy rule applies. The deeper knobs (propagation, isolation, read-only) are covered in [transaction propagation & isolation]({{ site.baseurl }}/jpa/tx-propagation/), and the transaction is also what bounds the [persistence context]({{ site.baseurl }}/jpa/persistence-context/).

**Where it shows up.** Every service that writes to a database. Getting the boundary wrong causes partial updates, lazy-loading exceptions and connections held open while slow HTTP calls run inside a transaction.

</details>

## The idea

- Put `@Transactional` on **service** methods: the unit of business work. Not on controllers, and usually not on repositories (Spring Data methods are already transactional individually).
- **Rollback rules:** by default, rollback on `RuntimeException` and `Error`, **commit** on checked exceptions. Change with `rollbackFor = Exception.class`.
- `@Transactional(readOnly = true)` on query methods lets Hibernate skip dirty checking and lets the driver route to a replica.
- A common pattern: `@Transactional(readOnly = true)` on the class, plain `@Transactional` on the write methods.

## In code

```java
@Service
@Transactional(readOnly = true)
public class TransferService {
    private final AccountRepository accounts;

    TransferService(AccountRepository accounts) { this.accounts = accounts; }

    @Transactional
    public void transfer(long from, long to, BigDecimal amount) {
        Account a = accounts.findById(from).orElseThrow();
        Account b = accounts.findById(to).orElseThrow();
        a.withdraw(amount);          // throws InsufficientFundsException (unchecked) -> rollback
        b.deposit(amount);
        // no save() needed: dirty checking flushes both changes at commit
    }

    public BigDecimal balance(long id) { return accounts.findById(id).orElseThrow().getBalance(); }
}
```

## Pitfalls & production gotchas

- **Checked exceptions commit.** A `throws IOException` method that fails halfway keeps its partial writes unless you add `rollbackFor`.
- **Catching and swallowing** the exception inside the method means Spring never sees it, so it commits.
- **Remote calls inside a transaction.** An HTTP call to a slow service holds a database connection for its whole duration; under load the pool runs dry. Do the call before or after the transaction.
- **"Transaction silently rolled back because it has been marked as rollback-only".** An inner `@Transactional` method threw, the exception was caught by the outer one, but the shared transaction was already doomed.
- **Self-invocation and private methods** bypass the proxy (see [AOP & proxies]({{ site.baseurl }}/boot/aop-proxies/)).

## Interview angle

> **What does `@Transactional` roll back by default?** Unchecked exceptions and errors, not checked exceptions.
>
> **Where should `@Transactional` go?** On the service layer, around one business operation.
>
> **What does `readOnly = true` do?** A hint: Hibernate sets flush mode to manual and skips dirty checking, and the JDBC connection can be marked read-only. It doesn't stop a native `UPDATE`.
>
> **How do you make an operation atomic across two microservices?** Not with `@Transactional`: use a saga or the transactional outbox.

## My notes

<p class="empty">Nothing here yet.</p>
