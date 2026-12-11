---
layout: track
slug: api
title: "API Design"
permalink: /api/
---

## Why this track

An API outlives the code behind it. Once a mobile app, a partner or another team depends on your endpoints, every naming choice, status code and payload shape becomes a promise. This track covers designing HTTP APIs that clients find predictable and that you can change without breaking anyone: REST and HTTP semantics, payloads and errors, paging, versioning and evolution, the reliability patterns (idempotency, ETags, async operations, webhooks, rate limits), and when to reach for gRPC, GraphQL or real-time streams instead.

### At a glance

| | |
|---|---|
| Stack | Spring Boot 3.4 MVC, Jackson, springdoc-openapi |
| Prerequisites | [Spring Boot](../boot/), especially REST controllers and exception handling |
| The one-sentence summary | Use HTTP the way it was designed, be consistent everywhere, and only ever make additive changes |

### Track map

**1 · HTTP done right**: [REST principles](rest-principles/) · [HTTP methods](http-semantics/) · [Status codes](status-codes/) · [Resource modelling & URLs](resource-modeling/)

**2 · The contract**: [Payload design](payload-design/) · [Error contracts](error-contracts/) · [Pagination & filtering](pagination-filtering/) · [OpenAPI](openapi/)

**3 · Change over time**: [Versioning](versioning/) · [Evolving without breaking clients](api-evolution/)

**4 · Reliability patterns**: [Idempotency keys](idempotency/) · [ETags & conditional requests](conditional-requests/) · [HTTP caching](http-caching/) · [Long-running operations](long-running/) · [Webhooks](webhooks/) · [Rate limiting](rate-limiting/)

**5 · Beyond REST**: [gRPC](grpc/) · [GraphQL](graphql/) · [Real-time: SSE & WebSockets](realtime/) · [File uploads & downloads](file-transfer/)

## My notes

<p class="empty">Nothing here yet.</p>
