---
layout: concept
track: sd
n: 10
slug: async-queues
title: "Queues, Async Processing & Backpressure"
gist: "Move slow or bursty work off the request path into queues and workers, smoothing spikes and decoupling services, while handling retries and ordering."
layers: [service, container]
permalink: /sd/async-queues/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A request that sends an email, generates a PDF, resizes images and updates a search index makes the user wait for all of it, and fails if any part fails. Moving that work to a **queue** lets the request return quickly while **workers** process the jobs at their own pace.

Queues also **absorb spikes**: a flash sale producing ten times normal orders fills the queue, and workers drain it over the following minutes instead of the database falling over. They **decouple** producers from consumers, and give natural points for **retries** and **dead-letter** handling. The costs are eventual consistency, duplicate deliveries, ordering questions, and the need to watch queue depth.

**Words you'll meet below**

- **Message queue**: a buffer of jobs consumed by workers (RabbitMQ, SQS).
- **Log-based broker**: an ordered, replayable log (Kafka).
- **Producer / consumer / worker**: sender / receiver / process doing the work.
- **At-least-once delivery**: messages may be delivered more than once.
- **Dead-letter queue (DLQ)**: where repeatedly failing messages go.
- **Backpressure**: slowing producers when consumers can't keep up.
- **Queue depth / lag**: how much work is waiting.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Message queues are among the oldest distributed systems tools (IBM MQ, JMS); cloud queues (SQS) and Kafka made them ubiquitous. Patterns like the transactional outbox make producing messages reliable.

**In this track.** Queues smooth load in [checkout]({{ site.baseurl }}/sd/design-checkout/) and [notifications]({{ site.baseurl }}/sd/design-notifications/), and enable eventual [consistency]({{ site.baseurl }}/sd/consistency-models/) choices. Details are in the Kafka track ([choosing a broker]({{ site.baseurl }}/kafka/choosing-a-broker/), [consumer lag]({{ site.baseurl }}/kafka/consumer-lag/)) and the microservices track ([outbox]({{ site.baseurl }}/micro/outbox/), [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/)).

**Where it shows up.** Email and notification sending, report generation, image processing, order fulfilment pipelines, and incident graphs showing growing queue depth.

</details>

## The idea

- **Synchronous path does the minimum** to give the user a correct answer; everything else is a job or event.
- **Reliable enqueue** with the outbox pattern, so database changes and messages don't diverge.
- **Idempotent consumers**, because at-least-once delivery means duplicates.
- **Retries with backoff**, then a DLQ with alerting and a replay tool.
- **Ordering only where needed** (per key), since global ordering limits throughput.
- **Autoscale workers on queue depth or lag**; cap concurrency to protect downstream systems.
- **Backpressure at the edge**: when queues are too deep, shed or delay low-priority work.

## In code

```java
@Service
class OrderPlacement {
    @Transactional
    public OrderView place(PlaceOrder cmd) {
        Order order = orders.save(Order.from(cmd));                 // fast, consistent part
        outbox.add("OrderPlaced", order.id(), OrderPlaced.of(order));   // same transaction
        return OrderView.of(order);                                 // respond now: 201 Created
    }
}

@Component
class ConfirmationEmailWorker {
    @KafkaListener(topics = "orders.placed", groupId = "emails", concurrency = "4")
    void on(OrderPlaced e) {
        if (!sentEmails.markIfFirst(e.orderId())) return;           // idempotent
        mailer.sendConfirmation(e);                                 // retries + DLT configured on the container
    }
}
```

## Pitfalls & production gotchas

- **Dual writes** (save to DB, then publish) losing or duplicating messages.
- **Non-idempotent consumers** charging or emailing twice.
- **Poison messages** blocking a partition forever without a DLQ.
- **Unbounded queue growth** unnoticed until hours of delay.
- **Async everything**, so users can't get immediate answers they need.

## Interview angle

> **Why put work on a queue?** To shorten request latency, absorb load spikes, decouple services and retry failures independently.
>
> **What delivery guarantee do most queues give?** At-least-once; consumers must be idempotent.
>
> **How do you handle messages that keep failing?** Retry with backoff, then move them to a dead-letter queue with alerting and a way to replay after fixing.

## My notes

<p class="empty">Nothing here yet.</p>
