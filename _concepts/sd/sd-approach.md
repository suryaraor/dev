---
layout: concept
track: sd
n: 1
slug: sd-approach
title: "How to Approach a System Design"
gist: "Clarify requirements, estimate scale, sketch the simplest design that works, then deepen the parts that are hard, stating trade-offs as you go."
layers: [client, controller, service, repository, db, container]
permalink: /sd/sd-approach/
---

<div class="intro" markdown="1">

**New to this? Start here.**

System design, at work or in an interview, isn't about producing the one correct diagram. It's about reasoning: understanding what's really needed, finding the parts that are genuinely hard at this scale, and making trade-offs explicit. Jumping straight to "Kafka, Redis, sharded Cassandra" without knowing whether the system has a hundred users or a hundred million is the classic mistake.

A dependable approach has four steps. **Clarify** functional and non-functional requirements. **Estimate** load and data size roughly. **Sketch** a simple end-to-end design that meets the requirements. **Deep-dive** into the bottlenecks and risky parts, discussing alternatives and their costs. Throughout, say what you're optimising for and what you're giving up.

**Words you'll meet below**

- **Functional requirements**: what the system does (place an order, send a message).
- **Non-functional requirements**: how well (latency, availability, consistency, durability, cost).
- **Back-of-the-envelope estimate**: rough numbers for requests, storage and bandwidth.
- **High-level design**: main components and data flow.
- **Bottleneck**: the component that limits throughput or latency first.
- **Trade-off**: gaining one property at the cost of another.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Design reviews in companies follow the same shape as interviews: requirements, constraints, options, decision. Architecture decision records (ADRs) capture the reasoning so future engineers understand why.

**In this track.** This page frames the rest: [estimation]({{ site.baseurl }}/sd/estimation/), the building blocks ([scaling]({{ site.baseurl }}/sd/scalability-basics/), [load balancing]({{ site.baseurl }}/sd/load-balancing/), [caching]({{ site.baseurl }}/sd/caching-strategies/), [sharding]({{ site.baseurl }}/sd/sharding/), [consistency]({{ site.baseurl }}/sd/consistency-models/), [queues]({{ site.baseurl }}/sd/async-queues/)), and worked designs like [a URL shortener]({{ site.baseurl }}/sd/design-url-shortener/) and [checkout]({{ site.baseurl }}/sd/design-checkout/). It draws on every earlier track, especially [microservices]({{ site.baseurl }}/micro/monolith-vs-microservices/) and [databases]({{ site.baseurl }}/db/replication/).

**Where it shows up.** Senior engineering interviews, design docs for new features, architecture reviews, and capacity planning.

</details>

## The idea

1. **Requirements (5–10 minutes)**
   - Core use cases; what's explicitly out of scope.
   - Users and scale: daily active users, read/write ratio, peak factor.
   - Quality targets: latency (p99), availability, consistency needs, durability, compliance.
2. **Estimates**: requests per second (average and peak), storage per year, bandwidth, hot data size.
3. **API and data model**: key endpoints or events; main entities and access patterns.
4. **High-level design**: clients, edge (CDN, gateway), services, data stores, async paths. Start simple: one service and one database may be the right answer.
5. **Deep dives**: the hardest parts at this scale (hot keys, consistency of money, fan-out, search), with options and trade-offs.
6. **Operational concerns**: failure modes, monitoring, deployments, cost.

Habits that help:

- **State assumptions** out loud and write them down.
- **Prefer boring technology** unless a requirement forces otherwise.
- **Name the trade-off** every time you choose ("eventual consistency for the feed, strong for payments").

## In code

```text
Design doc skeleton
1. Context and goals          what problem, for whom, success metrics
2. Requirements               functional / non-functional (numbers!)
3. Estimates                  RPS avg/peak, storage/yr, read:write
4. API                        endpoints / events, idempotency
5. Data model                 entities, keys, access patterns, indexes
6. Architecture               diagram + request flows (read path, write path)
7. Deep dives                 bottlenecks, consistency, failure handling
8. Alternatives considered    and why rejected
9. Operations                 SLOs, alerts, rollout plan, cost
10. Open questions
```

## Pitfalls & production gotchas

- **Designing before clarifying**, solving the wrong problem.
- **Premature scale**: microservices, sharding and queues for a system that fits on one database.
- **No numbers**, so choices are guesses.
- **Ignoring failure modes** and operations.
- **Presenting one option** without alternatives or trade-offs.

## Interview angle

> **How do you start a system design question?** Clarify functional and non-functional requirements and scale, then estimate load before drawing anything.
>
> **How do you decide what to deep-dive into?** Find the components most stressed by the requirements (highest load, strictest consistency, largest data) and discuss options for them.
>
> **What do interviewers look for?** Structured reasoning, sensible estimates, a working simple design, awareness of bottlenecks and failure modes, and explicit trade-offs.

## My notes

<p class="empty">Nothing here yet.</p>
