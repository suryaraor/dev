---
layout: concept
track: kafka
n: 9
slug: error-handling
title: "Error Handling, Retries & Dead-Letter Topics"
gist: "Retry transient failures with backoff, send poison records to a dead-letter topic, and choose between blocking and non-blocking retries."
layers: [service]
permalink: /kafka/error-handling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A consumer will meet records it can't process: a downstream service is down (transient), or the record itself is broken, unparseable or violates a rule (permanent). Treating both the same way causes trouble. Retrying a broken record forever blocks the partition behind it. Skipping a record because a database blipped loses data.

Good error handling **classifies** errors: retry transient ones with backoff, and after a limit, or immediately for permanent errors, publish the record to a **dead-letter topic** (DLT) with the error details, then move on. Someone (or something) inspects the DLT, fixes the cause, and replays.

**Words you'll meet below**

- **Transient vs permanent error**: likely to succeed on retry / never will.
- **Poison record**: a record that always fails processing.
- **Blocking retry**: retrying in place, pausing the partition.
- **Non-blocking retry**: forwarding to retry topics with delays, letting the partition continue.
- **Dead-letter topic (DLT)**: where unprocessable records go, with failure headers.
- **`DefaultErrorHandler`**: Spring Kafka's configurable handler for listener exceptions.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Dead-letter queues are a standard messaging pattern (RabbitMQ, SQS and every broker have them). Kafka has none built in; clients and frameworks implement them. Spring Kafka provides both blocking retries (`DefaultErrorHandler`) and non-blocking retry topics (`@RetryableTopic`).

**In this track.** Retry choice affects [ordering]({{ site.baseurl }}/kafka/ordering/); retries require [idempotent]({{ site.baseurl }}/micro/idempotent-consumers/) handlers; backoff follows the same principles as [timeouts and retries]({{ site.baseurl }}/micro/timeouts-retries/); DLT volume is something to alert on in [consumer lag]({{ site.baseurl }}/kafka/consumer-lag/) monitoring.

**Where it shows up.** `DefaultErrorHandler` beans, `@RetryableTopic` annotations, `*-dlt` topics nobody looks at, and runbooks for replaying dead letters.

</details>

## The idea

- **Deserialisation errors** are always permanent: use `ErrorHandlingDeserializer` so they reach the error handler instead of crashing the consumer.
- **Classify exceptions**: mark validation and business-rule exceptions as not retryable.
- **Blocking retries** (a few attempts with backoff) for transient errors when order matters; keep total time under the poll interval.
- **Non-blocking retries** (`@RetryableTopic`) when throughput matters more than per-key order, or retries need long delays.
- **DLT records carry context**: Spring adds headers with the original topic, partition, offset, exception and stack trace.
- **Own the DLT**: alert on new entries, have a tool or process to inspect and replay.

## In code

```java
@Bean
DefaultErrorHandler errorHandler(KafkaTemplate<Object, Object> template) {
    var recoverer = new DeadLetterPublishingRecoverer(template,
            (rec, ex) -> new TopicPartition(rec.topic() + "-dlt", rec.partition()));
    var backoff = new ExponentialBackOffWithMaxRetries(3);
    backoff.setInitialInterval(1_000); backoff.setMultiplier(2.0);     // 1 s, 2 s, 4 s
    var handler = new DefaultErrorHandler(recoverer, backoff);
    handler.addNotRetryableExceptions(ValidationException.class, UnknownProductException.class);
    return handler;
}

// non-blocking alternative for a notification consumer (order is not important)
@RetryableTopic(attempts = "4", backoff = @Backoff(delay = 30_000, multiplier = 4),
                exclude = ValidationException.class, dltTopicSuffix = "-dlt")
@KafkaListener(topics = "emails.v1", groupId = "mailer")
public void send(EmailRequested e) { mailer.send(e); }

@DltHandler
public void dead(EmailRequested e, @Header(KafkaHeaders.EXCEPTION_MESSAGE) String error) {
    alerts.raise("email dead-lettered", e.id(), error);
}
```

## Pitfalls & production gotchas

- **Infinite retries** (an old default in some setups) blocking a partition for days.
- **Retrying permanent errors**, wasting time and delaying everything behind them.
- **A DLT with no owner**: records pile up silently, which is data loss with extra steps.
- **Non-blocking retries for ordered state changes**, applying old states after new ones.
- **Blocking retries longer than `max.poll.interval.ms`**, triggering rebalances in the middle of retrying.

## Interview angle

> **How do you handle a poison message in Kafka?** Classify it as non-retryable (or retry a few times), publish it to a dead-letter topic with error metadata, commit past it, and alert.
>
> **Blocking vs non-blocking retries?** Blocking keeps per-partition order but stalls the partition; non-blocking uses retry topics to keep flowing but can reorder.
>
> **What do you do with records in a DLT?** Investigate, fix the cause (code or data), then replay them to the original topic; monitor the DLT continuously.

## My notes

<p class="empty">Nothing here yet.</p>
