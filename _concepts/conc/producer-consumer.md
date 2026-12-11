---
layout: concept
track: conc
n: 17
slug: producer-consumer
title: "Producer-Consumer & Blocking Queues"
gist: "Decouple threads that create work from threads that process it with a bounded queue that provides backpressure."
layers: [service]
permalink: /conc/producer-consumer/
---

<div class="intro" markdown="1">

**New to this? Start here.**

One part of a system creates work: reading lines from a file, receiving webhooks, scanning a table. Another part does the work: validating, enriching, writing to the database. If they run at different speeds, coupling them directly means the fast side waits for the slow side, or overwhelms it.

The **producer-consumer** pattern puts a **queue** between them. Producers add items; consumers take them. A **bounded blocking queue** makes it safe and self-regulating: when the queue is full, producers wait (backpressure); when it's empty, consumers wait. You can scale each side independently by changing the number of threads.

**Words you'll meet below**

- **Producer / consumer**: threads that create work / threads that process it.
- **`BlockingQueue`**: a queue whose `put` waits when full and `take` waits when empty.
- **`offer` / `poll` with timeout**: try to add / remove, giving up after a time.
- **Poison pill**: a special item telling consumers to stop.
- **Batching**: consumers taking several items at once with `drainTo`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** This is the in-process version of message queues: Kafka, RabbitMQ and SQS do the same between services, with durability. The pattern is also the [queue](https://suryarao.in/msds/ds/queues/) behind every thread pool. Going from an in-memory queue to a broker is the usual step when work must survive restarts.

**In this track.** It uses [concurrent collections]({{ site.baseurl }}/conc/concurrent-collections/) and [backpressure]({{ site.baseurl }}/conc/pool-sizing/); [executors]({{ site.baseurl }}/conc/executors/) are themselves a producer-consumer system. Consumers must handle [interruption]({{ site.baseurl }}/conc/threads/) to shut down cleanly.

**Where it shows up.** File imports, webhook ingestion buffers, log and metric shippers, batching writes to the database (see [batching]({{ site.baseurl }}/jpa/batching/)), and in-app event processing before moving to Kafka.

</details>

## The idea

- **Always bound the queue**; its size is how much work you're willing to buffer (and lose on a crash).
- Producers use `put` (wait) or `offer(timeout)` (give up and signal overload).
- Consumers use `take` in a loop, or `poll(timeout)` plus `drainTo` to process in batches.
- **Shutdown:** stop producers, then send one poison pill per consumer, or interrupt consumers and let them drain.
- **Durability:** an in-memory queue loses everything on a crash; use a database table or a broker when work must not be lost.

## In code

```java
record Row(long lineNo, String text) { }
static final Row POISON = new Row(-1, "");

BlockingQueue<Row> queue = new ArrayBlockingQueue<>(10_000);

Thread producer = Thread.ofPlatform().name("reader").start(() -> {
    try (var lines = Files.lines(file)) {
        long[] n = {0};
        lines.forEach(l -> { try { queue.put(new Row(++n[0], l)); } catch (InterruptedException e) { throw new RuntimeException(e); } });
        for (int i = 0; i < CONSUMERS; i++) queue.put(POISON);           // one pill per consumer
    } catch (Exception e) { log.error("reader failed", e); }
});

Runnable consumer = () -> {
    List<Row> batch = new ArrayList<>(500);
    try {
        while (true) {
            Row first = queue.take();
            if (first == POISON) break;
            batch.add(first);
            queue.drainTo(batch, 499);                                   // grab up to 499 more without waiting
            if (batch.remove(POISON)) { saveAll(batch); break; }
            saveAll(batch);                                              // one database batch
            batch.clear();
        }
    } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
};
```

## Pitfalls & production gotchas

- **Unbounded queues** buffer until the heap is gone.
- **Consumer exceptions** kill a consumer thread silently, and the queue fills; catch per item and record failures.
- **Losing work on deploy.** In-memory queues are emptied by restarts; drain on shutdown or persist the work.
- **One poison pill for many consumers** stops only one of them.
- **Ordering:** several consumers process items out of order; partition by key if order matters.

## Interview angle

> **How would you implement producer-consumer in Java?** A bounded `BlockingQueue` with producers calling `put` and consumers calling `take`, plus a shutdown signal.
>
> **Why bounded?** To apply backpressure to producers and cap memory and latency.
>
> **When would you replace it with Kafka or RabbitMQ?** When work must survive restarts, be shared across instances, or be consumed by other services.

## My notes

<p class="empty">Nothing here yet.</p>
