---
layout: concept
track: micro
n: 14
slug: sagas
title: "Sagas: Orchestration & Choreography"
gist: "A multi-service business transaction as a sequence of local transactions, each with a compensating action if a later step fails."
layers: [service]
permalink: /micro/sagas/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Placing an order might involve four services: create the order, reserve stock, charge the card, schedule shipping. Without a distributed transaction, how do you keep this consistent when the payment fails after stock was reserved?

A **saga** breaks the process into steps, each a **local transaction** in one service. If a step fails, the saga runs **compensating actions** for the steps already done, in reverse: release the stock, cancel the order. The steps can be coordinated by a central **orchestrator** that tells each service what to do, or by **choreography**, where each service reacts to the others' events.

**Words you'll meet below**

- **Saga**: a sequence of local transactions with compensations, forming one business transaction.
- **Compensating transaction**: a semantic undo of a completed step.
- **Orchestration**: a central coordinator sends commands and tracks state.
- **Choreography**: services react to each other's events without a coordinator.
- **Pivot step**: the point after which the saga can only go forward (for example, shipping).
- **Saga state / process manager**: the record of where a saga is.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The saga idea comes from a 1987 database paper (Garcia-Molina and Salem). Chris Richardson's microservices patterns made it the standard answer for cross-service consistency. Workflow engines (Temporal, Camunda, AWS Step Functions) are orchestrators that persist saga state and handle retries for you.

**In this track.** Sagas replace [distributed transactions]({{ site.baseurl }}/micro/distributed-transactions/); each step publishes via the [outbox]({{ site.baseurl }}/micro/outbox/) and consumes [idempotently]({{ site.baseurl }}/micro/idempotent-consumers/); choreography is pure [event-driven]({{ site.baseurl }}/micro/event-driven/) design.

**Where it shows up.** Order fulfilment, travel bookings (flight, hotel, car), account onboarding across systems, and refund flows.

</details>

## The idea

| | Orchestration | Choreography |
|---|---|---|
| Control | Central orchestrator sends commands | Services react to events |
| Visibility | The flow is in one place | Spread across services |
| Coupling | Orchestrator knows all participants | Services know only events |
| Best for | Complex flows, many steps, clear ownership | Simple flows with few steps |

Design rules:

- **Every step before the pivot needs a compensation**; compensations must be idempotent and retryable, and can't fail permanently (retry until they succeed, or escalate to a human).
- **Compensations are semantic**, not rollbacks: a refund, a cancellation email; the original action stays in the history.
- **Isolation is missing**: other requests may see intermediate states (stock reserved but order not paid); use pending states and reservations.
- **Persist saga state** so a crash resumes rather than restarts.
- **Timeouts:** a step that never answers must eventually trigger compensation.

## In code

```java
// a minimal orchestrator: state persisted, each step a command, replies advance the state
@Service
class PlaceOrderSaga {
    @Transactional
    void start(Order order) {
        sagas.save(new SagaState(order.id(), Step.RESERVE_STOCK));
        outbox.command("inventory.commands", new ReserveStock(order.id(), order.lines()));
    }

    @KafkaListener(topics = "inventory.replies", groupId = "order-saga")
    @Transactional
    void onInventory(StockReply r) {
        SagaState s = sagas.get(r.orderId());
        if (r.reserved()) { s.next(Step.CHARGE_PAYMENT); outbox.command("payments.commands", new Charge(r.orderId())); }
        else              { s.fail(); orders.reject(r.orderId(), "out of stock"); }
    }

    @KafkaListener(topics = "payments.replies", groupId = "order-saga")
    @Transactional
    void onPayment(PaymentReply r) {
        SagaState s = sagas.get(r.orderId());
        if (r.charged()) { s.next(Step.DONE); orders.confirm(r.orderId()); outbox.event(new OrderConfirmed(r.orderId())); }
        else {
            s.compensating();
            outbox.command("inventory.commands", new ReleaseStock(r.orderId()));   // compensation
            orders.reject(r.orderId(), "payment declined");
        }
    }
}
```

```text
Choreography of the same flow
OrderPlaced --> inventory reserves --> StockReserved --> payments charges --> PaymentCompleted --> orders confirms
                                                                      \-> PaymentFailed --> inventory releases, orders rejects
```

## Pitfalls & production gotchas

- **Choreography spaghetti**: with many steps, nobody can see the whole flow; switch to orchestration.
- **Non-idempotent steps** that double-charge when a message is redelivered.
- **Compensations that can fail** with no retry or escalation, leaving money taken and orders cancelled.
- **Ignoring the lack of isolation**: another request uses stock that's only tentatively reserved.
- **No timeouts**, leaving sagas stuck forever in an intermediate state.

## Interview angle

> **What is a saga?** A business transaction split into local transactions across services, with compensating actions to undo completed steps if a later one fails.
>
> **Orchestration vs choreography?** A central coordinator directing steps, versus services reacting to each other's events; orchestration is clearer for complex flows.
>
> **What is a compensating transaction?** A business-level undo, such as a refund or release, executed when a later saga step fails.

## My notes

<p class="empty">Nothing here yet.</p>
