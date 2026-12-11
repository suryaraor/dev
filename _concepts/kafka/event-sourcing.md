---
layout: concept
track: kafka
n: 16
slug: event-sourcing
title: "Event Sourcing"
gist: "Store every change as an immutable event and derive current state by replaying them, gaining full history and audit at the cost of complexity."
layers: [service, db]
permalink: /kafka/event-sourcing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Most systems store **current state**: the order's status is `SHIPPED`, the account balance is 120. How it got there is lost, or scattered in logs. **Event sourcing** flips this: the source of truth is the sequence of **events** (`OrderPlaced`, `ItemAdded`, `OrderPaid`, `OrderShipped`), stored forever. Current state is computed by replaying an entity's events.

You get a complete audit trail, the ability to answer "what did we know at 3 p.m. last Tuesday?", and the freedom to build new read models from history. You also take on real complexity: event schema evolution forever, projections to maintain, snapshots for long histories, and a learning curve for the team. It suits some domains (ledgers, compliance-heavy workflows) far better than others.

**Words you'll meet below**

- **Event store**: an append-only store of events per entity (stream), with optimistic concurrency.
- **Stream**: all events for one aggregate, in order.
- **Rehydration**: rebuilding an aggregate's state by applying its events.
- **Snapshot**: a saved state at some version, to avoid replaying everything.
- **Projection**: a read model built from events.
- **Upcasting**: converting old event versions to the current shape when reading.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Accounting ledgers and version control systems have always been event-sourced in spirit. Greg Young popularised the pattern in software with CQRS; tools include EventStoreDB, Axon Framework (Java) and Marten. Kafka is often used to *distribute* events but is a poor primary event store (no per-entity streams or optimistic concurrency per aggregate).

**In this track.** Event sourcing pairs with [CQRS]({{ site.baseurl }}/micro/cqrs/) projections, often built with [Kafka Streams]({{ site.baseurl }}/kafka/kafka-streams/) or consumers, and needs disciplined [schemas]({{ site.baseurl }}/kafka/schemas/). It's different from [event-driven]({{ site.baseurl }}/micro/event-driven/) integration, which can use events without storing state as events.

**Where it shows up.** Financial ledgers, booking systems, workflow and case management, audit-heavy domains, and debates about whether a team actually needs it.

</details>

## The idea

- **Append events per aggregate stream** with an expected version (optimistic concurrency): if someone else appended first, reload and retry.
- **Rehydrate** by folding events into state; snapshot every N events for long streams.
- **Events are facts in past tense**, immutable; corrections are new events (`PaymentRefunded`), never edits.
- **Projections** build query models; they're rebuildable from the event history.
- **Publish integration events** separately from internal domain events, so other services don't couple to your internal history.
- **Use it selectively**: one bounded context with strong audit or temporal needs, not the whole system.

## In code

```sql
create table event_store (
  stream_id   text        not null,
  version     int         not null,
  type        text        not null,
  payload     jsonb       not null,
  recorded_at timestamptz not null default now(),
  primary key (stream_id, version)              -- concurrent append at the same version fails
);
```

```java
sealed interface AccountEvent permits Opened, Deposited, Withdrawn { }
record Opened(String accountId, String owner) implements AccountEvent { }
record Deposited(BigDecimal amount) implements AccountEvent { }
record Withdrawn(BigDecimal amount) implements AccountEvent { }

record Account(String id, BigDecimal balance, int version) {
    static Account replay(List<AccountEvent> events) {
        Account a = new Account(null, BigDecimal.ZERO, 0);
        for (AccountEvent e : events) a = a.apply(e);
        return a;
    }
    Account apply(AccountEvent e) {
        return switch (e) {
            case Opened o    -> new Account(o.accountId(), BigDecimal.ZERO, version + 1);
            case Deposited d -> new Account(id, balance.add(d.amount()), version + 1);
            case Withdrawn w -> new Account(id, balance.subtract(w.amount()), version + 1);
        };
    }
    List<AccountEvent> withdraw(BigDecimal amount) {
        if (balance.compareTo(amount) < 0) throw new InsufficientFundsException();
        return List.of(new Withdrawn(amount));
    }
}

// command handling: load, decide, append with expected version
void withdraw(String accountId, BigDecimal amount) {
    var events = store.load(accountId);
    var account = Account.replay(events);
    store.append(accountId, account.version(), account.withdraw(amount));   // fails if version moved
}
```

## Pitfalls & production gotchas

- **Event sourcing everything**, including simple CRUD contexts.
- **Using Kafka topics as the event store**, without per-aggregate streams or concurrency checks.
- **Events that are really CRUD diffs** (`AccountUpdated` with a full copy), losing meaning.
- **Schema evolution debt**: every event version must be readable forever (upcasters).
- **Personal data in immutable events**, conflicting with deletion requirements; plan crypto-shredding.

## Interview angle

> **What is event sourcing?** Persisting state changes as an append-only sequence of events and deriving current state by replaying them.
>
> **What are its benefits and costs?** Full audit history, temporal queries and rebuildable read models, versus complexity in schema evolution, projections, snapshots and team skills.
>
> **How is concurrency handled?** Appends specify the expected stream version; a conflicting append fails and the command is retried on fresh state.

## My notes

<p class="empty">Nothing here yet.</p>
