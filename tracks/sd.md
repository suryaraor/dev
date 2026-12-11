---
layout: track
slug: sd
title: "System Design"
permalink: /sd/
---

## Why this track

This is the capstone. Every earlier track covers one layer in depth; system design is about putting the layers together under real constraints: millions of users, spiky traffic, money that must never be double-charged, data spread across regions. The first part gives you a method (requirements, estimates, a simple design, then deep dives) and the building blocks: stateless scaling, load balancing, caching, CDNs, read scaling, sharding, consistency, queues, ids, search, files and multi-region availability. The second part works through six classic designs end to end, each one leaning on concepts from the Spring, database, messaging and operations tracks.

### At a glance

| | |
|---|---|
| Stack | Everything so far: Spring Boot services, PostgreSQL, Redis, Kafka, object storage, CDNs, Kubernetes |
| Prerequisites | Ideally the [Databases](../db/), [Microservices](../micro/) and [Kafka](../kafka/) tracks |
| The one-sentence summary | Start from requirements and numbers, build the simplest design that meets them, and spend complexity only where the load or the correctness rules demand it |

### Track map

**1 · Method**: [Approaching a design](sd-approach/) · [Back-of-the-envelope estimation](estimation/)

**2 · Scaling building blocks**: [Stateless & horizontal scale](scalability-basics/) · [Load balancing](load-balancing/) · [Caching strategies](caching-strategies/) · [CDNs & the edge](cdn-edge/) · [Scaling reads](read-scaling/) · [Sharding](sharding/)

**3 · Data & distribution**: [Consistency, CAP & PACELC](consistency-models/) · [Queues & async processing](async-queues/) · [Unique IDs](id-generation/) · [Search at scale](search-at-scale/) · [Files & object storage](file-storage/) · [Multi-region availability](multi-region/)

**4 · Worked designs**: [URL shortener](design-url-shortener/) · [E-commerce checkout](design-checkout/) · [Activity feed](design-news-feed/) · [Real-time chat](design-chat/) · [Ticket booking](design-ticket-booking/) · [Notification service](design-notifications/)

## My notes

<p class="empty">Nothing here yet.</p>
