---
layout: concept
track: micro
n: 4
slug: decomposition
title: "Decomposing a Monolith: The Strangler Fig"
gist: "Replace a legacy system piece by piece behind a routing layer, never with a big-bang rewrite."
layers: [client, controller, service]
permalink: /micro/decomposition/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Rewriting a large legacy system from scratch is one of the riskiest projects in software: it takes years, the old system keeps changing underneath, and the new one ships late and missing behaviour nobody documented. The alternative is the **strangler fig** pattern, named after a vine that gradually grows around a tree until it replaces it.

You put a routing layer (often a gateway) in front of the old system. Then you build new functionality, or re-implement one capability at a time, in new services, and route those requests to them. The old system shrinks until it can be switched off. At every step, the whole system works and delivers value.

**Words you'll meet below**

- **Strangler fig**: incremental replacement of a legacy system behind a facade.
- **Facade / routing layer**: the component deciding whether a request goes to old or new.
- **Seam**: a place where the system can be split with limited disruption.
- **Branch by abstraction**: introducing an interface inside the code to switch implementations gradually.
- **Change data capture (CDC)**: streaming database changes to keep new services' data in sync.
- **Parallel run**: running old and new side by side and comparing results.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Martin Fowler named the pattern in 2004; it's the standard way large organisations modernise mainframes and monoliths. Sam Newman's *Monolith to Microservices* catalogues the techniques for code and data.

**In this track.** Routing is done by an [API gateway]({{ site.baseurl }}/micro/api-gateway/); extracted pieces follow [bounded contexts]({{ site.baseurl }}/micro/bounded-contexts/); data is split towards [database per service]({{ site.baseurl }}/micro/database-per-service/), often using the [outbox]({{ site.baseurl }}/micro/outbox/) or CDC to sync. Extracting from a [modular monolith]({{ site.baseurl }}/micro/modular-monolith/) is far easier.

**Where it shows up.** Legacy Java EE or mainframe modernisation, moving to the cloud, and any "we need to get off the old system" project.

</details>

## The idea

1. **Put a facade in front** (gateway or reverse proxy) routing everything to the monolith.
2. **Pick a first capability** with clear boundaries and real value (often new features, or an edge capability like notifications or search).
3. **Build it as a service**, route its paths to the new service.
4. **Handle data:** the new service gets its own store; sync with the monolith via events, CDC or APIs during the transition.
5. **Verify** with parallel runs or shadow traffic when correctness is critical.
6. **Remove the old code**, then repeat. Decommissioning is part of the plan, not an afterthought.

## In code

```yaml
# Spring Cloud Gateway as the strangler facade
spring:
  cloud:
    gateway:
      server:
        webmvc:
          routes:
            - id: new-catalogue                      # migrated: served by the new service
              uri: http://catalogue:8080
              predicates: [ "Path=/api/products/**" ]
            - id: new-checkout-canary                # 10% of checkout traffic to the new service
              uri: http://checkout:8080
              predicates: [ "Path=/api/checkout/**", "Weight=checkout, 10" ]
            - id: legacy-checkout
              uri: http://legacy-shop:8080
              predicates: [ "Path=/api/checkout/**", "Weight=checkout, 90" ]
            - id: legacy-everything-else             # default: the monolith
              uri: http://legacy-shop:8080
              predicates: [ "Path=/**" ]
```

## Pitfalls & production gotchas

- **Big-bang rewrites** that never catch up with the moving legacy system.
- **Starting with the hardest, most central piece** (the order core) instead of an edge with clear value.
- **New services still reading the monolith's database**, creating hidden coupling that blocks the next step.
- **Never removing old code**, ending up maintaining both forever.
- **Undocumented behaviour** in the legacy system; capture it with characterisation tests and parallel runs.

## Interview angle

> **How would you migrate a monolith to microservices?** Incrementally with the strangler fig: a routing facade, extracting one capability at a time, migrating its data, and removing the old code.
>
> **Why avoid a full rewrite?** It's long and risky, delivers no value until the end, and the old system keeps changing.
>
> **How do you split the data during migration?** Give the new service its own store and keep it in sync with events or change data capture until the monolith no longer needs the data.

## My notes

<p class="empty">Nothing here yet.</p>
