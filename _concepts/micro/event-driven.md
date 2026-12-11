---
layout: concept
track: micro
n: 17
slug: event-driven
title: "Event-Driven Architecture"
gist: "Services announce facts as events and others react, giving loose coupling and easy extension, paid for with eventual consistency and harder tracing."
layers: [service]
permalink: /micro/event-driven/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In an **event-driven architecture**, services communicate mainly by publishing **events**, records of things that happened, like `OrderPlaced`, `PaymentFailed` or `CustomerMovedHouse`. Other services subscribe to the events they care about and react. The publisher doesn't know or care who's listening.

This makes systems easy to extend: adding a loyalty-points service means subscribing to `OrderPlaced`, with no change to the orders service. Services can be down briefly without blocking others. The costs are real too: data is eventually consistent, flows are harder to follow, and event formats become contracts you must evolve carefully.

**Words you'll meet below**

- **Domain event**: a fact about something that happened in the business, named in the past tense.
- **Event notification**: a thin event saying something changed, with an id.
- **Event-carried state transfer**: a fat event containing the data consumers need.
- **Choreography**: services reacting to events without a coordinator.
- **Event schema**: the contract of an event's fields, versioned and evolved compatibly.
- **Event broker**: Kafka, RabbitMQ, cloud services like SNS/SQS, EventBridge or Pub/Sub.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Martin Fowler distinguishes four styles often lumped together as "event-driven": event notification, event-carried state transfer, event sourcing and CQRS. Kafka made durable event logs the backbone of many architectures; CloudEvents standardises event envelopes.

**In this track.** It builds on [asynchronous communication]({{ site.baseurl }}/micro/service-communication/), relies on the [outbox]({{ site.baseurl }}/micro/outbox/) and [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/), enables [choreographed sagas]({{ site.baseurl }}/micro/sagas/) and feeds [CQRS]({{ site.baseurl }}/micro/cqrs/) read models. Event contracts are tested like APIs ([contract testing]({{ site.baseurl }}/micro/contract-testing/)).

**Where it shows up.** Kafka topics between services, Spring's in-process [application events]({{ site.baseurl }}/boot/events/) as a first step, and integration with analytics and data platforms.

</details>

## The idea

- **Events are facts, in the past tense**, owned and published by the service where they happen.
- **Design event contents for consumers:** enough data to act without calling back (event-carried state transfer) for common needs, but not your entire internal model.
- **Versioned schemas**, evolved compatibly (add optional fields; never rename or remove without a new version). A schema registry enforces it.
- **Envelope metadata:** event id, type, time, source, aggregate id and version, correlation and trace ids.
- **Ordering per aggregate**: key messages by aggregate id.
- **Observability:** trace ids across events, consumer lag monitoring, and a way to replay.

## In code

```json
{
  "specversion": "1.0",
  "id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
  "type": "com.acme.orders.OrderPlaced.v1",
  "source": "/orders",
  "time": "2026-12-10T15:30:00Z",
  "subject": "order/981",
  "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
  "data": {
    "orderId": "981", "customerId": "42",
    "total": { "amount": "64.92", "currency": "USD" },
    "lines": [ { "sku": "TEA-001", "qty": 2 } ],
    "aggregateVersion": 1
  }
}
```

```java
// adding a new capability means adding a subscriber, nothing else changes
@KafkaListener(topics = "orders.v1", groupId = "loyalty")
@Transactional
void on(OrderPlaced e) {
    if (inbox.firstTime(e.id())) points.award(e.customerId(), e.total());
}
```

## Pitfalls & production gotchas

- **Events as disguised commands** (`SendWelcomeEmail` published "for whoever"): the publisher still depends on a specific reaction.
- **Leaking internal models** (serialising JPA entities into events), freezing your schema.
- **Breaking event changes** that crash consumers you don't know about.
- **Invisible flows**: nobody can say what happens after `OrderPlaced`; maintain an event catalogue (AsyncAPI) and tracing.
- **Using events for queries** ("who has customer 42?" via request-reply events) instead of APIs.

## Interview angle

> **What are the benefits and costs of event-driven architecture?** Loose coupling, easy extension and resilience to downtime, versus eventual consistency, harder debugging and schema evolution discipline.
>
> **Thin vs fat events?** Thin events carry ids and force consumers to call back; fat events carry state so consumers can act alone but expose more of the model.
>
> **How do you evolve event schemas safely?** Version them, make only compatible changes (add optional fields), and enforce with a schema registry or contract tests.

## My notes

<p class="empty">Nothing here yet.</p>
