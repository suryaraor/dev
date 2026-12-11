---
layout: concept
track: sd
n: 3
slug: scalability-basics
title: "Scaling Fundamentals: Stateless Services & Horizontal Scale"
gist: "Scale up until it hurts, then scale out stateless services behind a load balancer and push state into databases, caches and queues built for it."
layers: [service, container]
permalink: /sd/scalability-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Vertical scaling** (a bigger machine) is the simplest way to handle more load, and modern servers are huge. But it has a ceiling, a single point of failure, and costs that grow steeply. **Horizontal scaling** adds more machines and spreads the load, which needs services that don't keep important state in their own memory.

The standard shape: **stateless** application instances behind a **load balancer**, any instance able to serve any request, with state in shared systems designed for it (databases, caches, object storage, queues). Then the hard scaling problems move to the stateful tier, where replication, partitioning and caching come in.

**Words you'll meet below**

- **Vertical scaling**: bigger machines.
- **Horizontal scaling**: more machines.
- **Stateless service**: keeps no client state between requests in local memory.
- **Session affinity (sticky sessions)**: routing a client to the same instance.
- **Elasticity**: adding and removing capacity automatically.
- **Amdahl's law**: the serial part of work limits speed-up from parallelism.
- **Shared-nothing architecture**: nodes that don't share memory or disk.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The twelve-factor app made stateless processes a default for cloud services. Kubernetes and cloud autoscaling make horizontal scaling of stateless tiers routine; the remaining difficulty is in data.

**In this track.** Stateless instances sit behind [load balancing]({{ site.baseurl }}/sd/load-balancing/); state scales with [caching]({{ site.baseurl }}/sd/caching-strategies/), [read scaling]({{ site.baseurl }}/sd/read-scaling/) and [sharding]({{ site.baseurl }}/sd/sharding/). Autoscaling mechanics are in the ops track ([resources and autoscaling]({{ site.baseurl }}/ops/resources-autoscaling/)); session handling in [sessions vs tokens]({{ site.baseurl }}/sec/sessions-vs-tokens/).

**Where it shows up.** Capacity plans, autoscaling configurations, "why can't we just add more pods?" discussions (because the database is the bottleneck).

</details>

## The idea

- **Start vertical** for the database; it's often enough for a long time.
- **Make app instances stateless**: sessions in Redis or tokens, uploads in object storage, scheduled jobs coordinated (ShedLock) or moved to a single worker.
- **Scale out** stateless tiers behind a load balancer; autoscale on load.
- **Find the next bottleneck**: usually the database, then a hot dependency.
- **Reduce work before adding machines**: caching, better queries, async processing.
- **Contention kills scaling**: global locks, single counters, hot rows serialise everything.

## In code

```text
Before                                  After
[client] -> [app + in-memory session]   [client] -> [LB] -> [app] [app] [app]   (stateless, autoscaled)
              |                                         |        |       |
           [PostgreSQL]                             [Redis sessions/cache]  [PostgreSQL primary + replicas]
                                                    [S3 uploads]            [Kafka for async work]
```

```properties
# Spring Session in Redis: any instance can serve any user
spring.session.store-type=redis
spring.data.redis.host=redis.internal
```

## Pitfalls & production gotchas

- **Local state** (sessions, caches, files, scheduled jobs) breaking when you add instances.
- **Scaling the app tier** while the database is the bottleneck (adds connection pressure).
- **Hot rows** (a global counter, an inventory row for a flash sale).
- **Sticky sessions** hiding state problems until a node dies.

## Interview angle

> **Vertical vs horizontal scaling?** Vertical adds resources to one machine (simple, limited, single point of failure); horizontal adds machines (needs stateless design or data partitioning).
>
> **Why make services stateless?** So any instance can handle any request, enabling simple load balancing, autoscaling and failure recovery.
>
> **Where does state go then?** Into systems built for it: databases, caches, object storage and queues.

## My notes

<p class="empty">Nothing here yet.</p>
