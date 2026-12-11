---
layout: concept
track: sd
n: 14
slug: multi-region
title: "High Availability & Multi-Region Design"
gist: "Survive instance, zone and region failures with redundancy at every layer; go multi-region only when requirements justify the consistency and cost trade-offs."
layers: [container, db]
permalink: /sd/multi-region/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Failures happen at every scale: a process crashes, a node dies, a data centre loses power, a whole cloud region has an outage. **High availability** means the system keeps serving through these. The first and most cost-effective steps are within one region: multiple instances across **availability zones**, a database with a synchronous standby in another zone, and no single points of failure.

**Multi-region** designs protect against regional outages and bring data closer to global users, but they're far harder: data must be replicated across long distances, so you choose between latency and consistency, and failover has to be planned and practised. Choose a target from requirements: **RTO** (how long can we be down?) and **RPO** (how much data can we lose?).

**Words you'll meet below**

- **Availability zone (AZ)**: an isolated data centre within a region.
- **Single point of failure (SPOF)**: a component whose failure stops the system.
- **RTO / RPO**: recovery time objective / recovery point objective.
- **Active-passive**: one region serves, another stands by.
- **Active-active**: several regions serve traffic simultaneously.
- **Failover**: switching traffic to healthy infrastructure.
- **Data residency**: legal requirements on where data is stored.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Cloud providers design regions with multiple zones precisely so most applications can achieve high availability within a region. Multi-region active-active is common for global consumer products and uses databases built for it (Spanner, DynamoDB global tables, CockroachDB) or careful partitioning by region.

**In this track.** Multi-region designs depend on [consistency]({{ site.baseurl }}/sd/consistency-models/) choices, [global load balancing]({{ site.baseurl }}/sd/load-balancing/) and [CDNs]({{ site.baseurl }}/sd/cdn-edge/). Foundations: [replication]({{ site.baseurl }}/db/replication/), [backup and recovery]({{ site.baseurl }}/db/backup-recovery/), and Kubernetes [disruption budgets]({{ site.baseurl }}/ops/resources-autoscaling/).

**Where it shows up.** Availability targets in contracts, disaster recovery plans, region outage post-mortems, and data residency requirements in regulated markets.

</details>

## The idea

Levels of protection (each step costs more):

1. **Multi-instance, multi-AZ** stateless services; database with a synchronous standby in another AZ; zone-redundant storage. Covers most failures.
2. **Backups and point-in-time recovery** tested regularly; infrastructure as code to rebuild.
3. **Warm standby region** (active-passive): asynchronous replication, failover runbook, RPO of seconds to minutes.
4. **Active-active**: users served from the nearest region; data partitioned by region (each user's home region) or a globally consistent database; conflict handling for anything written in several regions.

Principles:

- **Remove SPOFs** systematically (including DNS, secrets, CI, third-party dependencies).
- **Practise failover** (game days); untested failover usually fails.
- **Partition by geography** where possible (EU users' data in the EU) to keep writes local and satisfy residency.
- **Static stability**: survive a zone loss without needing to scale up or change configuration during the incident.

## In code

```text
Active-passive across regions
  us-east (active)                         us-west (standby)
  LB -> app pods (3 AZs)                    LB -> app pods (scaled down, warm)
  PostgreSQL primary + sync standby (AZ b)  async replica  <- WAL streaming (lag ~1 s)  => RPO ~ seconds
  S3 bucket                                 cross-region replication
  DNS health-checked failover record: RTO ~ 5-15 min (promote replica, scale up, switch DNS)

Active-active by home region
  EU users -> eu-west (data stored in EU)     US users -> us-east
  Global services (catalogue) replicated read-only to both; writes to user data stay in the home region
```

## Pitfalls & production gotchas

- **Multi-region on paper**: replication set up, failover never tested.
- **Hidden single-region dependencies** (auth provider, secrets store, CI) that fail with the region.
- **Active-active with naive multi-master writes**, producing conflicts and lost updates.
- **Cost and complexity** of multi-region without a requirement for it.
- **Ignoring RPO**: asynchronous replication loses the last writes on failover.

## Interview angle

> **How do you make a service highly available within a region?** Run multiple instances across availability zones behind a load balancer, with a database standby in another zone and no single points of failure.
>
> **What are RTO and RPO?** Recovery time objective (maximum acceptable downtime) and recovery point objective (maximum acceptable data loss).
>
> **Active-active vs active-passive?** Active-active serves traffic from several regions (lower latency, harder consistency); active-passive keeps a standby for failover (simpler, some downtime and data-loss risk).

## My notes

<p class="empty">Nothing here yet.</p>
