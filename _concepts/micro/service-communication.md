---
layout: concept
track: micro
n: 5
slug: service-communication
title: "Synchronous vs Asynchronous Communication"
gist: "Request-response over HTTP or gRPC couples services in time; messaging decouples them at the cost of eventual consistency."
layers: [client, service]
permalink: /micro/service-communication/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Services need to talk. **Synchronous** communication (REST or gRPC) is a direct question: the order service calls the inventory service and waits for the answer. It's simple and familiar, but it couples the services in time: if inventory is slow or down, so is ordering.

**Asynchronous** communication sends **messages** or **events** through a broker like Kafka or RabbitMQ: the order service announces "order placed" and moves on; shipping and billing react in their own time. Services can be down briefly without breaking each other, at the cost of eventual consistency and harder end-to-end reasoning. Most systems use both, deliberately.

**Words you'll meet below**

- **Synchronous call**: the caller waits for a response.
- **Asynchronous messaging**: the sender doesn't wait; a broker delivers the message.
- **Command vs event**: "do this" (one intended receiver) / "this happened" (any number of listeners).
- **Temporal coupling**: both services must be up at the same time.
- **Fan-out**: one event consumed by many services.
- **Request-reply over messaging**: asynchronous requests with a correlation id and a reply channel.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Enterprise integration patterns (Hohpe and Woolf, 2003) catalogue messaging designs that are still current. Event-driven architectures spread with Kafka; synchronous APIs remain the norm for queries and user-facing request paths.

**In this track.** Synchronous calls need [timeouts and retries]({{ site.baseurl }}/micro/timeouts-retries/) and [circuit breakers]({{ site.baseurl }}/micro/circuit-breaker/); asynchronous flows need the [outbox]({{ site.baseurl }}/micro/outbox/), [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/) and [event-driven]({{ site.baseurl }}/micro/event-driven/) design. API design lives in the [API track]({{ site.baseurl }}/api/rest-principles/); messaging in depth in the [Kafka track]({{ site.baseurl }}/kafka/kafka-basics/).

**Where it shows up.** `RestClient` and gRPC stubs between services (see [HTTP clients]({{ site.baseurl }}/boot/http-clients/)), Kafka or RabbitMQ listeners, and incident reviews where one slow dependency cascaded.

</details>

## The idea

Use **synchronous** when:

- The caller needs the answer to continue (a query, a price, a validation).
- A user is waiting and the call is fast.
- Strong immediate consistency matters for that step.

Use **asynchronous** when:

- Something happened and others should react (order placed, user registered).
- Work is slow or can be deferred (emails, reports, downstream updates).
- You want services to tolerate each other's downtime.
- Many consumers need the same information.

Guidelines:

- **Avoid long synchronous chains** (A calls B calls C calls D); latency and failure probabilities multiply.
- **Keep data locally** that you'd otherwise fetch on every request, updated by events.
- **Name events in the past tense** (`OrderPlaced`) and commands in the imperative (`ReserveStock`).

## In code

```java
// synchronous: need the answer now, with a timeout and a fallback
Price price = pricingClient.get()
        .uri("/prices/{sku}", sku)
        .retrieve()
        .body(Price.class);

// asynchronous: announce a fact, let others react
@TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
void publish(OrderPlaced e) {
    kafka.send("orders.v1", e.orderId(), e);           // better: via the outbox, see that page
}

@KafkaListener(topics = "orders.v1", groupId = "shipping")
void onOrderPlaced(OrderPlaced e) { shipments.prepare(e.orderId()); }
```

## Pitfalls & production gotchas

- **Synchronous call chains** where each hop adds latency and a failure point.
- **Using events as remote procedure calls**, then waiting synchronously for a reply event.
- **Fat events vs thin events:** thin events force consumers to call back for data (re-coupling); fat events leak internal models. Include what consumers commonly need, in a versioned contract.
- **No plan for eventual consistency in the UI** ("your order is being processed").

## Interview angle

> **When would you use asynchronous messaging over REST between services?** When the sender doesn't need an immediate answer, for notifying many consumers, deferring slow work, or tolerating downtime of other services.
>
> **Command vs event?** A command asks a specific service to do something; an event states that something happened, for any interested listener.
>
> **What's wrong with long synchronous call chains?** Latencies add up and availabilities multiply, so one slow or failed service degrades everything upstream.

## My notes

<p class="empty">Nothing here yet.</p>
