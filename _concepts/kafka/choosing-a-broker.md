---
layout: concept
track: kafka
n: 20
slug: choosing-a-broker
title: "Kafka, RabbitMQ or a Cloud Queue?"
gist: "Logs for event streams and replay, queues for task distribution and routing, managed services when operations matter most."
layers: [service, container]
permalink: /kafka/choosing-a-broker/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"We need messaging" doesn't mean "we need Kafka". **Kafka** is a distributed log: great for event streams many consumers read, replay, high throughput and stream processing. **RabbitMQ** is a traditional message broker: great for task queues, per-message acknowledgements, flexible routing, priorities and delayed retries. **Cloud services** (SQS/SNS, Google Pub/Sub, Azure Service Bus, EventBridge) remove operations entirely, with their own limits.

Picking the right tool, or deliberately using two, saves a lot of fighting against a system's grain: building job queues on Kafka or replayable event history on RabbitMQ are both painful.

**Words you'll meet below**

- **Log-based broker**: stores messages in an ordered log; consumers track positions (Kafka, Pulsar, Kinesis).
- **Queue-based broker**: delivers messages to consumers and removes them on acknowledgement (RabbitMQ, SQS).
- **Exchange / binding / routing key**: RabbitMQ's routing model.
- **Competing consumers**: several workers taking tasks from one queue.
- **Visibility timeout**: SQS's period during which a received message is hidden from others.
- **Streams in RabbitMQ**: RabbitMQ's own append-only log feature.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The lines are blurring: RabbitMQ added streams, Kafka 4 adds share groups for queue-like consumption, and Pulsar offers both models. Still, each system's core design shapes its sweet spot. NATS and Redis Streams cover lighter-weight cases.

**In this track.** This page puts the [Kafka basics]({{ site.baseurl }}/kafka/kafka-basics/) in context. Patterns like the [outbox]({{ site.baseurl }}/micro/outbox/), [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/) and [sagas]({{ site.baseurl }}/micro/sagas/) apply whichever broker you choose; in-process queues are in [producer-consumer]({{ site.baseurl }}/conc/producer-consumer/).

**Where it shows up.** Architecture decisions, Spring AMQP vs Spring Kafka in the same codebase, migrations from one broker to another, and cloud cost reviews.

</details>

## The idea

| Need | Good fit |
|---|---|
| Event streams read by many services, replay, history | Kafka |
| High-throughput pipelines, CDC, stream processing | Kafka |
| Background jobs, competing workers, per-message ack | RabbitMQ, SQS, or Kafka 4 share groups |
| Complex routing (topic patterns, headers), priorities, per-message TTL and delays | RabbitMQ |
| Minimal operations, moderate volume, cloud-native | SQS/SNS, Pub/Sub, Service Bus |
| Request-reply messaging | RabbitMQ (or HTTP/gRPC) |

Questions to ask: Do consumers need to replay? How many independent consumers per message? Is per-key ordering needed? What volume and latency? Who will operate it?

## In code

```java
// RabbitMQ with Spring AMQP: a work queue with competing consumers and a dead-letter exchange
@Bean Queue thumbnailJobs() {
    return QueueBuilder.durable("thumbnails")
            .deadLetterExchange("dlx").deadLetterRoutingKey("thumbnails.dead")
            .build();
}

@RabbitListener(queues = "thumbnails", concurrency = "4-16")
void render(ThumbnailJob job) { images.renderThumbnail(job.imageKey()); }   // ack on success, nack -> DLX

// the same fact as an event on Kafka, for many independent consumers
kafka.send("images.v1", job.imageKey(), new ImageUploaded(job.imageKey(), job.ownerId()));
```

## Pitfalls & production gotchas

- **Kafka for long, uneven jobs** where one slow message blocks its partition.
- **RabbitMQ as an event history**: messages are gone after consumption, so new services can't replay.
- **Running Kafka yourself** for modest volumes when a managed queue would do.
- **Vendor lock-in surprises** with cloud services' limits (message size, retention, ordering scope).
- **Two brokers without a clear rule** for which one to use when.

## Interview angle

> **Kafka vs RabbitMQ?** Kafka is a replicated log for high-throughput streams, many independent consumers and replay; RabbitMQ is a broker for task queues, per-message acknowledgement and flexible routing.
>
> **When would you choose a managed cloud queue?** When operational simplicity matters more than features or throughput, and its limits fit the use case.
>
> **Can Kafka act as a work queue?** Traditionally only per partition, which suffers head-of-line blocking; Kafka 4's share groups add queue-style consumption.

## My notes

<p class="empty">Nothing here yet.</p>
