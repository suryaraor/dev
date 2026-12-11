---
layout: concept
track: boot
n: 2
slug: bean-lifecycle
title: "Bean Scopes & Lifecycle"
gist: "When a bean is created, how many instances exist, which hooks run, and when it is destroyed."
layers: [container]
permalink: /boot/bean-lifecycle/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Once Spring is creating your objects, two questions follow: **how many** copies of each object should exist, and **when** do they come and go?

The answer to the first is the bean's **scope**. Most beans are singletons: one instance shared by the whole application. The answer to the second is the **lifecycle**: Spring creates the object, injects its dependencies, runs any setup method you marked, hands it out for as long as the application runs, and calls your cleanup method at shutdown.

**Words you'll meet below**

- **Scope**: how many instances of a bean exist and how long each lives.
- **Singleton**: one instance per container, the default.
- **Prototype**: a new instance every time the bean is requested.
- **Request / session scope**: one instance per HTTP request or per user session.
- **`@PostConstruct` / `@PreDestroy`**: methods Spring calls after setup and before shutdown.
- **BeanPostProcessor**: a hook that can inspect or wrap every bean as it is created.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every managed runtime has an object lifecycle: servlets have `init` and `destroy`, Android activities have `onCreate` and `onDestroy`, Vue components have `onMounted` and `onUnmounted`. Spring's version matters more than most because so much of Spring's behaviour (proxies, configuration binding, validation) is attached to beans during that lifecycle.

**In this track.** It builds on [dependency injection]({{ site.baseurl }}/boot/ioc-di/). The `BeanPostProcessor` step is exactly where the [AOP proxies]({{ site.baseurl }}/boot/aop-proxies/) behind [`@Transactional`]({{ site.baseurl }}/boot/transactional/), [`@Async`]({{ site.baseurl }}/boot/async-scheduling/) and [`@Cacheable`]({{ site.baseurl }}/boot/caching/) get created. Request scope only makes sense once you know the [request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/).

**Where it shows up.** Warming caches or opening connection pools at startup, flushing buffers at shutdown during [graceful shutdown]({{ site.baseurl }}/boot/packaging-startup/), and the classic production bug of a singleton accidentally holding per-user state.

</details>

## The idea

The lifecycle of a singleton, in order:

1. Instantiate (call the constructor, injecting constructor dependencies).
2. Inject setter and field dependencies.
3. `Aware` callbacks (`setBeanName`, `setApplicationContext`) if implemented.
4. `BeanPostProcessor.postProcessBeforeInitialization`.
5. Init callbacks: `@PostConstruct`, then `InitializingBean.afterPropertiesSet`, then a custom `initMethod`.
6. `BeanPostProcessor.postProcessAfterInitialization`. **This is where proxies are created**, so what other beans receive may be a proxy, not your object.
7. In use.
8. At shutdown: `@PreDestroy`, `DisposableBean.destroy`, custom `destroyMethod`.

Scopes: `singleton` (default), `prototype`, and in web apps `request`, `session` and `application`.

## In code

```java
@Component
public class RateCache {
    private final Map<String, BigDecimal> rates = new ConcurrentHashMap<>();
    private final RatesClient client;

    public RateCache(RatesClient client) { this.client = client; }

    @PostConstruct
    void warm() { rates.putAll(client.fetchAll()); }   // dependencies are ready here

    @PreDestroy
    void close() { rates.clear(); }
}

@Component
@Scope(value = WebApplicationContext.SCOPE_REQUEST, proxyMode = ScopedProxyMode.TARGET_CLASS)
public class RequestContext {
    private String tenantId;       // safe: one instance per HTTP request
    // getters and setters
}
```

The `proxyMode` lets a singleton inject `RequestContext`: it receives a proxy that looks up the current request's instance on every call.

## Pitfalls & production gotchas

- **Prototype inside a singleton.** It is injected once, so you get one instance forever. Use `ObjectProvider<T>.getObject()` or a scoped proxy when you really need a fresh one.
- **Heavy work in `@PostConstruct`.** It blocks startup and, in Kubernetes, can trip the startup probe. Prefer `ApplicationReadyEvent` (see [application events]({{ site.baseurl }}/boot/events/)) for work that can happen after the app is up.
- **Calling `@Transactional` methods from `@PostConstruct`.** The proxy may not be fully set up for self-calls; do the work in a separate bean or after startup.
- **Prototype beans are not destroyed by Spring.** `@PreDestroy` never runs for them; you own their cleanup.

## Interview angle

> **What is the default scope, and is a singleton bean thread-safe?** Singleton. Spring does nothing to make it thread-safe: keep it stateless or use thread-safe structures.
>
> **How do you get a new prototype instance from a singleton?** `ObjectProvider`, a lookup method (`@Lookup`), or a scoped proxy.
>
> **Where in the lifecycle are AOP proxies created?** In `postProcessAfterInitialization`, by an auto-proxy creator `BeanPostProcessor`.

## My notes

<p class="empty">Nothing here yet.</p>
