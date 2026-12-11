---
layout: concept
track: sd
n: 2
slug: estimation
title: "Back-of-the-Envelope Estimation"
gist: "Turn users and behaviour into requests per second, storage and bandwidth with round numbers, so design choices are grounded in scale."
layers: [db, container]
permalink: /sd/estimation/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Should we shard the database?" depends on numbers you can estimate in two minutes: how many writes per second, how much data per year, how big the hot working set is. **Back-of-the-envelope estimation** uses round figures and powers of ten to get within an order of magnitude, which is enough to rule options in or out.

The basic moves: users times actions per day gives requests per day; divide by about 100,000 seconds per day for average requests per second; multiply by a peak factor (2–10x). Multiply writes by record size for storage growth. Compare results with rough capacities of common components, and you know where the pressure is.

**Words you'll meet below**

- **DAU**: daily active users.
- **QPS / RPS**: queries or requests per second.
- **Peak factor**: ratio of peak to average load.
- **Read:write ratio**: proportion of reads to writes.
- **Working set**: the data accessed frequently, which should fit in memory.
- **Order of magnitude**: a factor of ten.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Jeff Dean's "latency numbers every programmer should know" popularised reasoning with rough constants. Real capacity planning uses load tests and production metrics; estimates tell you where to look.

**In this track.** Estimates guide [scaling]({{ site.baseurl }}/sd/scalability-basics/), [caching]({{ site.baseurl }}/sd/caching-strategies/), [sharding]({{ site.baseurl }}/sd/sharding/) and every worked design such as [the news feed]({{ site.baseurl }}/sd/design-news-feed/). Validate with [load testing]({{ site.baseurl }}/test/performance-testing/).

**Where it shows up.** Design interviews, capacity planning, cost estimates for new features, and sanity checks on vendor quotes.

</details>

## The idea

Handy constants (round on purpose):

| Quantity | Approximation |
|---|---|
| Seconds per day | about 100,000 (86,400) |
| Seconds per month | about 2.5 million |
| 1 million requests per day | about 12 per second average |
| Main memory read | about 100 ns |
| SSD random read | about 100 µs |
| Network round trip in a data centre | about 0.5 ms |
| Cross-continent round trip | about 100–150 ms |
| A well-tuned PostgreSQL primary | thousands to tens of thousands of simple writes per second |
| A Redis instance | around 100,000 simple operations per second |
| A Kafka partition | tens of MB per second |

Method:

1. **Traffic**: DAU × actions per user per day ÷ 100,000 = average RPS; × peak factor.
2. **Split reads and writes**.
3. **Storage**: writes per day × record size × retention (plus indexes and replicas, roughly 2–3x).
4. **Bandwidth**: RPS × response size.
5. **Memory for cache**: hot fraction × total data.
6. **Compare with capacities** to find what needs scaling.

## In code

```text
Example: order history for a shop with 10M DAU
  Reads : 10M users x 5 history views/day = 50M/day  -> ~500 RPS avg, ~2,500 RPS peak (5x)
  Writes: 10M x 0.1 orders/day = 1M orders/day       -> ~12 RPS avg, ~60 RPS peak
  Storage: 1M orders/day x 2 KB (order + lines) = 2 GB/day -> ~730 GB/yr, ~2 TB/yr with indexes and replica
  Cache: last 30 days hot = 60 GB raw; cache summaries only (200 B) -> 6 GB fits easily in Redis
Conclusion: one PostgreSQL primary handles writes; read replicas or a cache handle reads;
            partition the orders table by month for retention; no sharding needed yet.
```

## Pitfalls & production gotchas

- **False precision**: debating 86,400 vs 100,000 instead of the conclusion.
- **Forgetting peaks**, sizing for averages.
- **Ignoring replication and index overhead** in storage.
- **Not converting estimates into decisions**.

## Interview angle

> **How many requests per second is 100 million requests per day?** About 1,000–1,200 on average; peaks may be several times higher.
>
> **Why estimate at all?** To decide whether simple designs suffice or which components need scaling, caching or partitioning.
>
> **What numbers do you estimate first?** Peak RPS split into reads and writes, storage growth per year, and the hot working-set size.

## My notes

<p class="empty">Nothing here yet.</p>
