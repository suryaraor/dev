---
layout: concept
track: kafka
n: 8
slug: ordering
title: "Ordering Guarantees"
gist: "Kafka orders records within a partition only; key by the entity that needs ordering and keep that order through retries and processing."
layers: [service]
permalink: /kafka/ordering/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Events often have to be processed in order: `OrderPlaced` before `OrderPaid` before `OrderShipped`. Kafka guarantees order **within a partition**, not across a topic. So if all of an order's events share a key, they go to the same partition and are read in sequence.

That guarantee can still be broken downstream: by producers retrying without idempotence, by consumers processing records in parallel threads, by retry topics that send a failed record "around the back" while later ones continue, or by adding partitions. Preserving order end to end means knowing all of these.

**Words you'll meet below**

- **Per-partition ordering**: records in a partition are stored and read in offset order.
- **Per-key ordering**: achieved by sending all records for a key to one partition.
- **`max.in.flight.requests.per.connection`**: concurrent unacknowledged produce requests (up to 5 is safe with idempotence).
- **Head-of-line blocking**: a stuck record blocking all later records in its partition.
- **Sequence / version number**: an application-level counter to detect out-of-order events.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Total ordering across a whole system is expensive (it requires a single sequence); most systems settle for per-entity ordering, which partitioned logs provide cheaply. When events come from several sources, versions or timestamps let consumers resolve order themselves.

**In this track.** Ordering depends on [partitions and keys]({{ site.baseurl }}/kafka/partitions/), the [idempotent producer]({{ site.baseurl }}/kafka/producers/), and consumer design in [error handling]({{ site.baseurl }}/kafka/error-handling/) (blocking vs non-blocking retries). Versions for stale updates appear in [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/).

**Where it shows up.** State-change events for orders, accounts and devices; CDC streams from databases; and bugs where a "cancelled" order becomes "paid" again.

</details>

## The idea

- **Key by the aggregate** whose events must be ordered.
- **Producer:** idempotence on (default), so retries don't reorder.
- **Consumer:** process each partition sequentially; parallelise across partitions, or within a partition only by key (the Confluent parallel consumer does this).
- **Retries:** blocking retries keep order but stall the partition; non-blocking retry topics keep the partition moving but can reorder events for that key. Choose per use case.
- **Defensive consumers:** carry a version per aggregate and ignore older versions.
- **Never increase partitions** on a topic where key ordering matters without a migration plan.

## In code

```java
// events carry the aggregate version
record OrderStatusChanged(String orderId, String status, long version, Instant at) { }

@KafkaListener(topics = "orders.v1", groupId = "order-view")
@Transactional
public void on(OrderStatusChanged e) {
    int updated = jdbc.update("""
        update order_view set status = ?, version = ?, updated_at = ?
        where order_id = ? and version < ?""",
        e.status(), e.version(), e.at(), e.orderId(), e.version());
    if (updated == 0) log.debug("ignored stale or duplicate event {} v{}", e.orderId(), e.version());
}
```

## Pitfalls & production gotchas

- **Dispatching records to a thread pool** inside a listener, losing per-partition order.
- **Non-blocking retry topics** for state-change events, applying an old state after a newer one.
- **Keyless records** for events that needed ordering.
- **Different keys for the same entity** across producers (order id as a number in one, a string in another).

## Interview angle

> **What ordering does Kafka guarantee?** Order within a partition; with consistent keys, order per key.
>
> **How can ordering break even with correct keys?** Non-idempotent producer retries, parallel processing within a partition, non-blocking retry topics, or increasing partitions.
>
> **How do consumers defend against out-of-order events?** Include a version or sequence per entity and ignore updates older than the stored version.

## My notes

<p class="empty">Nothing here yet.</p>
