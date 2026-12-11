---
layout: concept
track: kafka
n: 6
slug: offsets
title: "Offsets & Commit Strategies"
gist: "Where a group has got to in each partition; committing after processing gives at-least-once, committing before gives at-most-once."
layers: [service]
permalink: /kafka/offsets/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A consumer group remembers its progress as a committed **offset** per partition, stored in Kafka's internal `__consumer_offsets` topic. After a restart or rebalance, consumption resumes from the committed offset. When you commit relative to processing decides your delivery guarantee.

Commit *after* processing, and a crash in between means the record is processed again (**at least once**). Commit *before* processing, and a crash means the record is skipped (**at most once**). For business events you almost always want at-least-once plus idempotent handling. Spring's listener container commits after your listener returns, which gives exactly that.

**Words you'll meet below**

- **Committed offset**: the next offset the group will read after a restart.
- **Auto-commit**: the client commits periodically in the background (`enable.auto.commit`).
- **Manual commit**: the application decides when to commit (sync or async).
- **AckMode**: Spring's setting for when the container commits (`BATCH`, `RECORD`, `MANUAL`, ...).
- **Offset reset**: moving a group's offsets to reprocess or skip records.
- **`__consumer_offsets`**: the compacted internal topic storing commits.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Offsets turn Kafka's log into a replayable source: resetting offsets is how you reprocess after bugs or backfill new consumers. Storing offsets atomically with results (in the same database transaction, or with Kafka transactions) is how exactly-once processing is achieved.

**In this track.** Commit timing defines [delivery semantics]({{ site.baseurl }}/kafka/delivery-semantics/); [exactly-once]({{ site.baseurl }}/kafka/exactly-once/) commits offsets inside transactions; [rebalances]({{ site.baseurl }}/kafka/consumer-groups/) are where commit gaps cause duplicates.

**Where it shows up.** Spring `AckMode` settings, replays after incidents using `kafka-consumer-groups.sh --reset-offsets`, and duplicate or missing events after crashes.

</details>

## The idea

- **Spring default:** auto-commit disabled; the container commits after the listener returns for each poll batch (`AckMode.BATCH`). Exceptions trigger the error handler before any commit.
- **Avoid client auto-commit** for business processing: it commits on a timer, regardless of whether processing finished.
- **`AckMode.RECORD`** commits after each record (fewer duplicates on crash, more commit overhead).
- **`MANUAL_IMMEDIATE`** when processing is asynchronous and you acknowledge later.
- **Offsets in your database** (with `ConsumerSeekAware`) when you want exactly-once into that database.
- **Resetting offsets** requires the group to be inactive (all consumers stopped).

## In code

```java
// manual acknowledgement after asynchronous work completes
@KafkaListener(topics = "documents.v1", groupId = "indexer",
               properties = "enable.auto.commit=false")
public void on(DocumentUploaded e, Acknowledgment ack) {
    indexer.index(e).thenRun(ack::acknowledge);     // container configured with AckMode.MANUAL
}
```

```yaml
spring:
  kafka:
    listener:
      ack-mode: batch            # default: commit after each poll's records are processed
```

```bash
# replay the last 6 hours for the shipping group (stop the consumers first)
kafka-consumer-groups.sh --bootstrap-server kafka:9092 --group shipping --topic orders.v1 \
  --reset-offsets --to-datetime 2026-12-10T09:00:00.000 --execute

# skip a poison record at partition 3 offset 1041
kafka-consumer-groups.sh --bootstrap-server kafka:9092 --group shipping \
  --topic orders.v1:3 --reset-offsets --to-offset 1042 --execute
```

## Pitfalls & production gotchas

- **Auto-commit with asynchronous processing**: offsets committed for work that later fails, so data is lost.
- **Acknowledging out of order** with manual acks, committing past records not yet processed.
- **Offsets expiring** for groups inactive longer than `offsets.retention.minutes` (7 days default), then resetting unexpectedly.
- **Resetting offsets on the wrong group** (always `--dry-run` first).

## Interview angle

> **How does commit timing affect delivery guarantees?** Commit after processing gives at-least-once; commit before gives at-most-once.
>
> **When does Spring Kafka commit offsets by default?** After the listener has processed the records from a poll (`AckMode.BATCH`), with client auto-commit disabled.
>
> **How do you reprocess the last day of events?** Stop the group's consumers and reset its offsets to a timestamp, then restart; handlers must be idempotent.

## My notes

<p class="empty">Nothing here yet.</p>
