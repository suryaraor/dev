---
layout: concept
track: jpa
n: 6
slug: fetch-types
title: "Lazy vs Eager Loading"
gist: "Lazy associations load only when touched, which saves work but fails once the session is closed."
layers: [repository]
permalink: /jpa/fetch-types/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When you load an order, should Hibernate also load its customer, its lines, each line's product and each product's supplier? Loading everything every time is slow. Loading nothing means something has to happen later when you do need it.

**Lazy loading** solves this by putting a stand-in (a **proxy**) where the associated object would be. The real data is fetched the first time you touch it. That works well inside a transaction, but touch it after the transaction has ended and you get the most famous Hibernate error of all: `LazyInitializationException`.

**Words you'll meet below**

- **`FetchType.LAZY` / `EAGER`**: load the association on first access / together with the owner.
- **Proxy**: a generated subclass standing in for an entity that hasn't been loaded yet.
- **`LazyInitializationException`**: thrown when a lazy association is accessed after its persistence context closed.
- **Open Session In View (OSIV)**: keeping the persistence context open until the HTTP response is written.
- **Fetch plan**: the decision, per use case, of which associations to load.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Lazy loading is a general trade-off between doing work early and doing it on demand: the same idea as lazy evaluation in functional languages or lazy-loaded images on the web. In ORMs it trades fewer upfront joins for the risk of many small queries later.

**In this track.** It applies to the [associations]({{ site.baseurl }}/jpa/relationships/) you mapped. Done carelessly it causes the [N+1 problem]({{ site.baseurl }}/jpa/n-plus-one/); the fixes are in [fetch strategies]({{ site.baseurl }}/jpa/fetch-strategies/) and [DTO projections]({{ site.baseurl }}/jpa/projections/). The exception exists because the [persistence context]({{ site.baseurl }}/jpa/persistence-context/) closes with the [transaction]({{ site.baseurl }}/boot/transactional/).

**Where it shows up.** JSON serialization of entities in controllers, background threads touching entities loaded elsewhere, and the debate over whether to turn OSIV off (yes).

</details>

## The idea

- Defaults: `@ManyToOne` and `@OneToOne` are **EAGER**; `@OneToMany` and `@ManyToMany` are **LAZY**. Make everything lazy and choose eager loading per query.
- EAGER in the mapping is global and can't be undone by a query; LAZY in the mapping plus a fetch join where needed gives control.
- A lazy to-one is a proxy: calling `getId()` doesn't load it, any other getter does.
- **OSIV** (`spring.jpa.open-in-view=true` by default) avoids the exception by keeping the session open through view rendering, at the cost of a database connection per request and hidden queries from the web layer. Set it to `false` and load what each use case needs in the service.

## In code

```java
@Transactional(readOnly = true)
public OrderView view(long id) {
    Order o = orders.findWithLinesById(id).orElseThrow();   // fetch join: lines loaded in one query
    return OrderView.from(o);                                // map to a DTO while the session is open
}

// in the controller, with open-in-view=false:
// return orders.findById(id).get().getLines();   // LazyInitializationException
```

```yaml
spring:
  jpa:
    open-in-view: false
```

## Pitfalls & production gotchas

- **"Fixing" the exception with EAGER.** It makes every load of the entity fetch the association, forever. Fix the use case instead.
- **`hibernate.enable_lazy_load_no_trans=true`** opens a new session per lazy access: an N+1 generator. Never use it.
- **Returning entities from controllers** triggers lazy loads during JSON serialization (or fails without OSIV). Return DTOs.
- **Passing entities to `@Async` methods** or other threads: they're detached there.
- **Proxies and `instanceof` / `getClass()`.** A proxy's class is a generated subclass; use `Hibernate.getClass()` or `Hibernate.unproxy()`.

## Interview angle

> **What causes `LazyInitializationException` and how do you fix it?** Accessing a lazy association after the session closed. Fetch what the use case needs inside the transaction (fetch join, entity graph, DTO projection); don't switch to EAGER or rely on OSIV.
>
> **What are the default fetch types?** To-one eager, to-many lazy.
>
> **What is Open Session In View and why disable it?** It keeps the persistence context open for the whole request; it hides N+1 queries in the web layer and holds connections longer.

## My notes

<p class="empty">Nothing here yet.</p>
