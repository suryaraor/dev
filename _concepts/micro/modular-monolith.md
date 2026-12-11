---
layout: concept
track: micro
n: 2
slug: modular-monolith
title: "The Modular Monolith & Spring Modulith"
gist: "One deployable with strictly separated modules, internal APIs and events, giving most of the design benefits of microservices without the network."
layers: [service]
permalink: /micro/modular-monolith/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Between a tangled monolith ("big ball of mud") and a fleet of microservices sits the **modular monolith**: one application, one deployment, often one database, but internally split into **modules** with clear boundaries. Each module owns its domain logic and data, exposes a small API to the others, and hides everything else. Modules talk through those APIs or through **events**.

You get the clean design, team ownership and the option to extract a module into a service later, without paying for network calls, distributed transactions and service orchestration now. **Spring Modulith** helps by verifying module boundaries in tests and providing reliable in-process events.

**Words you'll meet below**

- **Module**: a cohesive part of the application with a public API and hidden internals.
- **Module boundary**: the rule that other modules may only use the public API.
- **Application events**: in-process events used to decouple modules.
- **Event publication registry**: Spring Modulith's persisted record of events, so listeners aren't lost on failure.
- **ArchUnit**: a library for testing architecture rules.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Shopify, Basecamp and many others run large modular monoliths successfully. The approach is often recommended as the default starting point, with service extraction driven by real needs. In Java, package structure, JPMS [modules]({{ site.baseurl }}/java/modules/), ArchUnit and Spring Modulith are the tools.

**In this track.** It's the middle path in [monolith vs microservices]({{ site.baseurl }}/micro/monolith-vs-microservices/); modules map to [bounded contexts]({{ site.baseurl }}/micro/bounded-contexts/); module events foreshadow [event-driven]({{ site.baseurl }}/micro/event-driven/) services and the [outbox]({{ site.baseurl }}/micro/outbox/).

**Where it shows up.** New Spring Boot applications, refactoring legacy monoliths, and Spring's [application events]({{ site.baseurl }}/boot/events/) used between modules.

</details>

## The idea

- **Package by module** (`com.acme.shop.orders`, `...payments`), not by layer (`controllers`, `services`).
- **Public API** at the module's top-level package; internals in sub-packages that other modules can't use (Spring Modulith enforces this).
- **Data ownership:** each module owns its tables; no other module queries them directly. Separate schemas make this visible.
- **Communicate by events** for side effects (order placed leads to invoice created), and by API calls for queries.
- **Test modules in isolation** with `@ApplicationModuleTest`.
- **Extraction path:** a module that's well isolated can become a service by replacing calls with HTTP and events with a broker.

## In code

```text
com.acme.shop
 ├── orders              <- module API: OrderService, OrderPlaced event
 │    └── internal       <- hidden: entities, repositories, helpers
 ├── payments
 │    └── internal
 └── shipping
      └── internal
```

```java
// orders module publishes
@Service
@Transactional
public class OrderService {
    private final ApplicationEventPublisher events;
    public OrderService(ApplicationEventPublisher events) { this.events = events; }
    public void place(PlaceOrder cmd) {
        Order order = repo.save(Order.from(cmd));
        events.publishEvent(new OrderPlaced(order.id(), order.total()));
    }
}

// shipping module reacts after commit, asynchronously, with the publication persisted
@Component
class ShippingListener {
    @ApplicationModuleListener
    void on(OrderPlaced e) { shipments.prepare(e.orderId()); }
}

// fails the build if any module reaches into another's internals or cycles exist
class ModularityTests {
    @Test void verify() { ApplicationModules.of(ShopApplication.class).verify(); }
}
```

## Pitfalls & production gotchas

- **Boundaries only on paper**: without automated checks, shortcuts creep in within weeks.
- **Shared JPA entities** across modules, with relationships crossing boundaries; reference other modules by id.
- **Synchronous call webs** between modules recreate the tangle; prefer events for side effects.
- **One giant transaction** spanning modules, which won't survive extraction later.

## Interview angle

> **What is a modular monolith?** A single deployable application with strongly enforced internal module boundaries, each module owning its logic and data.
>
> **Why start with one?** You get clear design and team ownership without distributed-system costs, and can extract services later if needed.
>
> **How do you enforce module boundaries in Spring?** Package structure plus Spring Modulith's verification or ArchUnit tests in the build.

## My notes

<p class="empty">Nothing here yet.</p>
