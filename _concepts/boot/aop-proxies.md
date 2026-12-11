---
layout: concept
track: boot
n: 7
slug: aop-proxies
title: "AOP & Proxies"
gist: "Spring adds behaviour like transactions, caching and security by wrapping your bean in a proxy that runs code before and after each call."
layers: [container, service]
permalink: /boot/aop-proxies/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some concerns cut across your whole codebase: starting a transaction, checking permissions, caching a result, timing a method. Writing that code inside every method would bury the actual business logic.

**Aspect-Oriented Programming (AOP)** lets you write the concern once and apply it to many methods. Spring does it with **proxies**: when another bean asks for your `OrderService`, it actually receives a stand-in object that runs the extra code and then calls your real method. You never see the proxy, but it's why annotations like `@Transactional` work, and why they sometimes mysteriously don't.

**Words you'll meet below**

- **Cross-cutting concern**: behaviour needed in many places, such as logging, security or transactions.
- **Aspect**: a module that implements one cross-cutting concern.
- **Advice**: the code an aspect runs (before, after or around a method).
- **Pointcut**: an expression that selects which methods get the advice.
- **Proxy**: the generated wrapper object that intercepts calls to your bean.
- **Self-invocation**: a method calling another method on the same object, which bypasses the proxy.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** AOP came out of Xerox PARC in the 1990s (AspectJ). Spring uses a lighter, proxy-based form that works only on method calls between beans. The same "wrap it" idea appears as middleware in Express, decorators in Python and interceptors in gRPC.

**In this track.** Proxies are created in the [bean lifecycle]({{ site.baseurl }}/boot/bean-lifecycle/). They are the mechanism behind [`@Transactional`]({{ site.baseurl }}/boot/transactional/), [`@Async`]({{ site.baseurl }}/boot/async-scheduling/), [`@Cacheable`]({{ site.baseurl }}/boot/caching/) and method security. Spring Data [repositories]({{ site.baseurl }}/jpa/spring-data-repos/) are proxies too, with no class of yours behind them at all.

**Where it shows up.** The single most common Spring bug: "my `@Transactional` / `@Cacheable` / `@Async` does nothing". Nine times out of ten it is self-invocation or a non-public method, both explained below.

</details>

## The idea

Two proxy kinds:

- **JDK dynamic proxy:** implements the bean's interfaces. Only interface methods are intercepted.
- **CGLIB proxy:** a generated subclass. Spring Boot uses this by default (`spring.aop.proxy-target-class=true`). It cannot intercept `final` methods or `final` classes.

A call from *another bean* goes through the proxy. A call from *inside* the same object (`this.other()`) goes straight to the target and skips all advice.

## In code

```java
@Aspect
@Component
class TimingAspect {
    @Around("@annotation(com.acme.Timed)")
    Object time(ProceedingJoinPoint pjp) throws Throwable {
        long start = System.nanoTime();
        try { return pjp.proceed(); }
        finally { log.info("{} took {} ms", pjp.getSignature().toShortString(),
                           (System.nanoTime() - start) / 1_000_000); }
    }
}
```

The self-invocation trap:

```java
@Service
class ReportService {
    public void runAll() {
        for (var id : ids()) generate(id);     // this.generate: NOT proxied, no transaction
    }

    @Transactional
    public void generate(long id) { /* ... */ }
}
```

Fixes: move `generate` to another bean (best), or inject the bean into itself lazily, or use `TransactionTemplate` directly.

## Pitfalls & production gotchas

- **Self-invocation** skips the proxy, as above.
- **Private, `final` and `static` methods** are not intercepted. Spring 6 does intercept protected and package-private methods for CGLIB proxies, but keep advised methods public to be safe.
- **Objects created with `new`** are not beans and have no proxy.
- **Order of aspects** matters (for example, retry outside the transaction). Set it with `@Order`.
- **Debugging.** A bean's class name ending in `$$SpringCGLIB$$0` is the proxy; stack traces show the interceptor chain.

## Interview angle

> **Why doesn't `@Transactional` work when I call the method from the same class?** Self-invocation bypasses the proxy that starts the transaction.
>
> **JDK proxy vs CGLIB?** Interface-based vs subclass-based. Boot defaults to CGLIB; neither can intercept `final` or `private` methods.
>
> **Name some Spring features built on AOP.** Transactions, caching, `@Async`, method security (`@PreAuthorize`), `@Retryable`, Spring Data repositories.

## My notes

<p class="empty">Nothing here yet.</p>
