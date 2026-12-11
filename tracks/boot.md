---
layout: track
slug: boot
title: "Spring Boot & the Spring Container"
permalink: /boot/
---

## Why this track

Most Java backend work today is Spring Boot work, and most Spring Boot surprises come from not knowing what the framework does on your behalf. Why does `@Transactional` do nothing when called from the same class? Why did adding a dependency make the app try to connect to Redis? Why do requests fail during every deployment? This track explains the machinery: how beans are created and wired, how Boot configures itself, how a request travels through the app, and what it takes to run the service in production.

### At a glance

| | |
|---|---|
| Versions | Java 21, Spring Boot 3.4, Spring Framework 6.2 |
| Prerequisites | Comfortable Java (classes, interfaces, generics, lambdas); basic HTTP and SQL |
| Next track | [JPA & Hibernate](../jpa/), the data layer under the services described here |

### Track map

**1 · The container** (how objects are created and wired): [Inversion of Control & DI](ioc-di/) · [Bean scopes & lifecycle](bean-lifecycle/) · [Component scanning](component-scan/) · [Auto-configuration & starters](auto-configuration/) · [Externalized configuration](externalized-config/) · [Profiles](profiles/)

**2 · Behaviour added by proxies**: [AOP & proxies](aop-proxies/) · [`@Transactional` boundaries](transactional/)

**3 · The web layer** (one request, start to finish): [DispatcherServlet & the request lifecycle](dispatcher-servlet/) · [REST controllers](rest-controllers/) · [Bean Validation](validation/) · [Exception handling](exception-handling/) · [Filters vs interceptors](filters-interceptors/)

**4 · Inside the service**: [Application events](events/) · [`@Async`, `@Scheduled` & virtual threads](async-scheduling/) · [Caching](caching/) · [HTTP clients](http-clients/)

**5 · Production**: [Actuator, health & metrics](actuator/) · [Testing with slices](testing-slices/) · [Packaging, startup & graceful shutdown](packaging-startup/)

## My notes

<p class="empty">Nothing here yet.</p>
