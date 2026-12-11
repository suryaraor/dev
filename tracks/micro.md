---
layout: track
slug: micro
title: "Microservices & Distributed Systems"
permalink: /micro/
---

## Why this track

Splitting a system into services turns method calls into network calls and one database into many. Suddenly calls can hang, data is only eventually consistent, "save and publish" can lose messages, and one slow dependency can take everything down. This track covers when microservices are worth it (and when a modular monolith is better), how to draw boundaries, how services find and call each other safely, and the patterns that keep distributed data correct: database per service, sagas, the outbox, idempotent consumers, events and CQRS.

### At a glance

| | |
|---|---|
| Stack | Spring Boot 3.4, Spring Cloud 2024.0 (Gateway, LoadBalancer), Resilience4j, Spring Modulith, Kafka, Kubernetes |
| Prerequisites | [Spring Boot](../boot/), [API Design](../api/) and [Databases](../db/) |
| The one-sentence summary | Draw boundaries around the business, put a timeout on every call, and never write to two systems without an outbox |

### Track map

**1 · Shape of the system**: [Monolith vs microservices](monolith-vs-microservices/) · [Modular monolith](modular-monolith/) · [Bounded contexts](bounded-contexts/) · [Strangler fig](decomposition/)

**2 · Talking to each other**: [Sync vs async](service-communication/) · [API gateway & BFF](api-gateway/) · [Service discovery](service-discovery/) · [Configuration](config-management/)

**3 · Resilience**: [Timeouts & retries](timeouts-retries/) · [Circuit breakers](circuit-breaker/) · [Bulkheads & load shedding](bulkheads/)

**4 · Distributed data**: [Database per service](database-per-service/) · [Distributed transactions](distributed-transactions/) · [Sagas](sagas/) · [Transactional outbox](outbox/) · [Idempotent consumers](idempotent-consumers/)

**5 · Events & beyond**: [Event-driven architecture](event-driven/) · [CQRS](cqrs/) · [Service mesh](service-mesh/) · [Contract testing](contract-testing/)

## My notes

<p class="empty">Nothing here yet.</p>
