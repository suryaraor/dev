---
layout: concept
track: micro
n: 1
slug: monolith-vs-microservices
title: "Monolith vs Microservices"
gist: "Independent deployability for independent teams, paid for with network calls, distributed data and operational complexity."
layers: [client, controller, service, db]
permalink: /micro/monolith-vs-microservices/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **monolith** is one application, deployed as one unit, usually with one database. A **microservice architecture** splits the system into many small services, each owning its data, deployed independently and talking over the network.

Microservices became fashionable because of how large companies like Amazon and Netflix scaled their *organisations*: hundreds of teams shipping without waiting for each other. They come with a heavy price: every call can fail or be slow, data is spread across databases, debugging spans many logs, and you need serious automation. For many systems, a well-structured monolith is the better choice, at least at first.

**Words you'll meet below**

- **Monolith**: a single deployable application.
- **Microservice**: a small, independently deployable service owning a business capability and its data.
- **Independent deployability**: releasing one service without coordinating with others.
- **Distributed monolith**: services that must be changed and deployed together, getting the costs of both.
- **Conway's law**: systems mirror the communication structure of the organisations that build them.
- **Fallacies of distributed computing**: false assumptions like "the network is reliable" and "latency is zero".

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The term was popularised around 2014 (James Lewis and Martin Fowler). By the 2020s many teams had swung back towards modular monoliths after experiencing the overhead; the consensus now is "monolith first, extract services when there's a clear reason". The decision is as much about team structure as technology.

**In this track.** The middle ground is the [modular monolith]({{ site.baseurl }}/micro/modular-monolith/); good boundaries come from [bounded contexts]({{ site.baseurl }}/micro/bounded-contexts/); migration uses the [strangler fig]({{ site.baseurl }}/micro/decomposition/). The costs show up as [communication]({{ site.baseurl }}/micro/service-communication/) failures, [distributed data]({{ site.baseurl }}/micro/database-per-service/) and [distributed transactions]({{ site.baseurl }}/micro/distributed-transactions/).

**Where it shows up.** Architecture decisions at the start of a project, re-platforming legacy systems, and interviews ("design this as microservices" and "why not?").

</details>

## The idea

| | Monolith | Microservices |
|---|---|---|
| Deployment | One unit, all together | Each service independently |
| Data | One database, joins and ACID transactions | Database per service, eventual consistency |
| Calls | In-process, fast, reliable | Network: slow, can fail, need timeouts and retries |
| Scaling | Whole app | Per service |
| Teams | Coordination needed as teams grow | Teams own services end to end |
| Operations | Simple | Needs CI/CD, observability, platform automation |
| Debugging | One log, one stack trace | Distributed tracing, many logs |

Reasons that justify microservices: many teams blocked on each other's releases, parts with very different scaling or availability needs, different technology needs, strong isolation requirements. Reasons that don't: "it's modern", small team, unclear domain boundaries.

## In code

```text
Monolith (modular)                         Microservices
+------------------------------+           +---------+   +-----------+   +----------+
| orders | payments | catalogue|           | orders  |-->| payments  |   | catalogue|
|   (modules with clear APIs)  |           |  DB     |   |  DB       |   |  DB      |
+--------------+---------------+           +----+----+   +-----------+   +----------+
               |                                |  events via Kafka
          one database                     +----v-----+
                                           | shipping |
                                           +----------+
```

## Pitfalls & production gotchas

- **Distributed monolith**: services sharing a database or needing lockstep deployments.
- **Too many, too small** ("nanoservices"), where one request crosses ten network hops.
- **Microservices without platform investment**: no automated deployments, tracing or central logging.
- **Splitting before understanding the domain**, then constantly moving logic between services.
- **Chatty synchronous chains** where one slow service takes down everything upstream.

## Interview angle

> **When would you choose microservices over a monolith?** When multiple teams need independent deployment, or parts have very different scaling, availability or technology needs, and you can afford the operational overhead.
>
> **What is a distributed monolith?** A system split into services that are still tightly coupled (shared database, coordinated releases), with the costs of both styles.
>
> **What does Conway's law imply for architecture?** Service boundaries tend to follow team boundaries, so design both together.

## My notes

<p class="empty">Nothing here yet.</p>
