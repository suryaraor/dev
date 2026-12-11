---
layout: concept
track: boot
n: 14
slug: events
title: "Application Events"
gist: "Publish an event when something happens and let any number of listeners react, without the publisher knowing about them."
layers: [service, container]
permalink: /boot/events/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When an order is placed, several things should happen: send a confirmation email, update stock, record an audit entry. If `OrderService` calls each of those directly, it ends up depending on half the application.

With **events**, `OrderService` just announces "an order was placed". Other beans **listen** for that announcement and do their own work. The publisher doesn't know who is listening, so you can add a new reaction without touching the order code.

**Words you'll meet below**

- **Event**: an object describing something that happened, such as `OrderPlaced`.
- **Publisher**: code that announces the event with `ApplicationEventPublisher`.
- **Listener**: a method annotated `@EventListener` that runs when a matching event is published.
- **`@TransactionalEventListener`**: a listener that waits for the surrounding transaction to commit (or roll back).
- **Lifecycle events**: events Spring itself publishes, such as `ApplicationReadyEvent`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** This is the observer pattern, and a small, in-process version of event-driven architecture. The same idea at system scale is a message broker like Kafka or RabbitMQ (a track on the roadmap), and in domain-driven design these are **domain events**. Spring Modulith builds on application events to keep a modular monolith's modules decoupled.

**In this track.** Events are plain beans and [dependency injection]({{ site.baseurl }}/boot/ioc-di/) underneath. `@TransactionalEventListener` ties them to [`@Transactional`]({{ site.baseurl }}/boot/transactional/) boundaries, and `@Async` listeners hand the work to another thread (see [async & scheduling]({{ site.baseurl }}/boot/async-scheduling/)). `ApplicationReadyEvent` is the right place for post-startup work (see [bean lifecycle]({{ site.baseurl }}/boot/bean-lifecycle/)).

**Where it shows up.** Decoupling modules inside a monolith, sending emails only after a commit, cache invalidation, and the first step toward the transactional outbox when events must leave the process.

</details>

## The idea

- Events are synchronous by default: listeners run on the publisher's thread, inside its transaction, before `publishEvent` returns.
- `@TransactionalEventListener` (default phase `AFTER_COMMIT`) runs only if the transaction commits, which is exactly right for emails and external calls.
- Add `@Async` to a listener to run it on another thread.
- Events are in memory: if the process dies, pending events are lost. For guaranteed delivery, store them (the outbox pattern, or Spring Modulith's event publication registry).

## In code

```java
public record OrderPlaced(long orderId, String customerEmail) { }

@Service
class OrderService {
    private final ApplicationEventPublisher events;
    private final OrderRepository orders;
    // constructor omitted

    @Transactional
    public long place(CreateOrder cmd) {
        Order o = orders.save(Order.from(cmd));
        events.publishEvent(new OrderPlaced(o.getId(), cmd.email()));
        return o.getId();
    }
}

@Component
class ConfirmationMailer {
    @Async
    @TransactionalEventListener                      // only after the order really committed
    void on(OrderPlaced e) { mail.sendConfirmation(e.customerEmail(), e.orderId()); }
}

@Component
class Warmup {
    @EventListener(ApplicationReadyEvent.class)
    void ready() { /* runs once the app is fully started and serving */ }
}
```

## Pitfalls & production gotchas

- **Plain `@EventListener` inside a transaction.** If the transaction later rolls back, the email was already sent. Use `@TransactionalEventListener`.
- **Writing to the database in an `AFTER_COMMIT` listener** runs after the transaction is finished; you need `@Transactional(propagation = REQUIRES_NEW)` on the listener for its own transaction.
- **Exceptions in synchronous listeners** propagate to the publisher and can roll back its transaction.
- **Lost events.** In-memory events don't survive a crash or deployment. If an event must be delivered, persist it.

## Interview angle

> **Are Spring events synchronous?** Yes by default; use `@Async` for asynchronous listeners.
>
> **Why use `@TransactionalEventListener`?** So side effects happen only after the data they describe is committed.
>
> **When would you replace application events with Kafka?** When other services need the event, or delivery must survive restarts.

## My notes

<p class="empty">Nothing here yet.</p>
