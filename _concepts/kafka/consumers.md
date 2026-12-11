---
layout: concept
track: kafka
n: 4
slug: consumers
title: "Consumers & the Poll Loop"
gist: "Consumers pull batches of records, process them, and commit how far they got; slow processing and the poll interval are the usual troublemakers."
layers: [service]
permalink: /kafka/consumers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Kafka consumers **pull** data. In a loop, a consumer calls `poll()`, receives a batch of records from its assigned partitions, processes them, and **commits** its position (offset) so that after a restart it continues where it left off. Spring's `@KafkaListener` runs this loop for you and calls your method per record or per batch.

The loop has one important rule: the consumer must call `poll()` again within `max.poll.interval.ms` (five minutes by default). If processing a batch takes longer, Kafka assumes the consumer is dead, takes its partitions away, and gives them to another consumer, which reprocesses the same records. Slow handlers are the most common source of mysterious duplicates and rebalance storms.

**Words you'll meet below**

- **Poll loop**: repeatedly fetching and processing records.
- **`max.poll.records`**: maximum records returned per poll.
- **`max.poll.interval.ms`**: maximum time between polls before the consumer is considered failed.
- **Heartbeat / session timeout**: how the group coordinator knows the consumer process is alive.
- **`auto.offset.reset`**: where to start when a group has no committed offset (`earliest` or `latest`).
- **Listener container**: Spring's component running the poll loop and invoking your listener.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The pull model lets each consumer go at its own pace and batch naturally; push-based brokers (RabbitMQ) use prefetch limits for similar control. Kafka 4's new consumer group protocol moves rebalance logic to the broker, making rebalances faster and less disruptive.

**In this track.** Consumers work inside [consumer groups]({{ site.baseurl }}/kafka/consumer-groups/); commits are covered in [offsets]({{ site.baseurl }}/kafka/offsets/); failure handling in [error handling]({{ site.baseurl }}/kafka/error-handling/); lag in [consumer lag]({{ site.baseurl }}/kafka/consumer-lag/). Every consumer must be [idempotent]({{ site.baseurl }}/micro/idempotent-consumers/).

**Where it shows up.** `@KafkaListener` methods, rebalance logs ("member left the group"), duplicate processing after deployments, and tuning for slow handlers.

</details>

## The idea

- **Keep processing per poll well under `max.poll.interval.ms`**: lower `max.poll.records` for slow handlers, or raise the interval deliberately.
- **Don't block forever** inside handlers: timeouts on every remote call.
- **Concurrency in Spring:** `concurrency = 3` runs three consumers (threads) in the group from one application instance; useful only up to the partition count.
- **Per-record vs batch listeners**: batch listeners help bulk database writes.
- **`auto.offset.reset`**: `earliest` for new services that must see history, `latest` for "only new events"; decide explicitly.
- **Graceful shutdown**: finish the current batch and commit before leaving the group.

## In code

```java
@KafkaListener(topics = "orders.v1", groupId = "shipping", concurrency = "3")
public void on(OrderPlaced e, @Header(KafkaHeaders.RECEIVED_PARTITION) int partition,
               @Header(KafkaHeaders.OFFSET) long offset) {
    shipments.prepare(e.orderId());          // idempotent, with timeouts on remote calls
}

// batch listener for bulk inserts
@KafkaListener(topics = "clicks.v1", groupId = "click-loader", batch = "true")
public void load(List<Click> clicks) {
    clickRepo.insertBatch(clicks);           // one multi-row insert per poll
}
```

```yaml
spring:
  kafka:
    consumer:
      group-id: shipping
      auto-offset-reset: earliest
      max-poll-records: 100
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: org.springframework.kafka.support.serializer.ErrorHandlingDeserializer
      properties:
        spring.deserializer.value.delegate.class: org.springframework.kafka.support.serializer.JsonDeserializer
        spring.json.trusted.packages: com.acme.events
        max.poll.interval.ms: 300000
```

## Pitfalls & production gotchas

- **Slow batches exceeding `max.poll.interval.ms`**, causing rebalances and reprocessing loops.
- **Deserialization errors** (a bad record) crashing the consumer forever; use `ErrorHandlingDeserializer`.
- **Concurrency above partition count**, leaving idle threads.
- **`auto-offset-reset: latest`** on a new group skipping events produced before it started.
- **Trusting all packages** in JSON deserialisation (`trusted.packages: "*"`), a security risk with type headers.

## Interview angle

> **What happens if a consumer takes too long to process records?** It exceeds `max.poll.interval.ms`, is removed from the group, its partitions are reassigned, and uncommitted records are processed again elsewhere.
>
> **What does `auto.offset.reset` control?** Where a consumer group starts when it has no committed offset: the earliest available record or only new ones.
>
> **How do you scale consumption?** More consumers in the same group, up to the number of partitions.

## My notes

<p class="empty">Nothing here yet.</p>
