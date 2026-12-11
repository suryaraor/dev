---
layout: concept
track: conc
n: 14
slug: scoped-values
title: "ThreadLocal & Scoped Values"
gist: "Per-thread context like the current user or tenant: ThreadLocal is mutable and leaky, ScopedValue is immutable, bounded and inherited."
layers: [service, filter]
permalink: /conc/scoped-values/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some information should be available everywhere during a request without being passed through every method: the current user, the tenant id, a correlation id, the open transaction. Java's traditional tool is **`ThreadLocal`**: a variable with a separate value for each thread.

It works, but it's mutable, easy to leak (forget to remove it on a pooled thread and the next request sees stale data), and expensive with millions of virtual threads. **`ScopedValue`** is the modern replacement: you bind a value for the duration of a call, it's read-only inside, it disappears automatically afterwards, and child tasks in structured concurrency inherit it.

**Words you'll meet below**

- **`ThreadLocal`**: a variable with an independent value per thread.
- **`InheritableThreadLocal`**: copies the parent thread's value into child threads at creation.
- **`ScopedValue`**: an immutable value bound for a bounded scope (final in Java 25).
- **Binding**: associating a value with a scoped value for the duration of a `run` or `call`.
- **Context propagation**: carrying such values across thread hops (executors, async calls).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every server framework needs request context: Go passes `context.Context` explicitly, .NET has `AsyncLocal`, Kotlin coroutines have `CoroutineContext`. Implicit context is convenient but hides dependencies; scoped values keep the convenience while making lifetimes explicit.

**In this track.** `ThreadLocal` leaks on pooled [executor]({{ site.baseurl }}/conc/executors/) threads are a classic [memory leak]({{ site.baseurl }}/jvm/memory-leaks/); [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) make per-thread caches costly; [structured concurrency]({{ site.baseurl }}/conc/structured-concurrency/) subtasks inherit scoped values.

**Where it shows up.** Spring's `SecurityContextHolder`, `TransactionSynchronizationManager` and `RequestContextHolder` are all `ThreadLocal`-based, as is logging's MDC (see [filters & interceptors]({{ site.baseurl }}/boot/filters-interceptors/)). Losing them across `@Async` calls is a common bug (see [async & scheduling]({{ site.baseurl }}/boot/async-scheduling/)).

</details>

## The idea

- `ThreadLocal`: `set` / `get` / **always `remove` in a `finally`**, especially on pooled threads.
- Values don't follow work to other threads; use a `TaskDecorator` (Spring), Micrometer's context-propagation library, or pass values explicitly.
- `ScopedValue.where(KEY, value).run(() -> ...)` binds for the call; `KEY.get()` reads; nested bindings can shadow; there's no `set`.
- Prefer passing context as parameters when it's only needed in a few places; implicit context is for cross-cutting data.

## In code

```java
// ThreadLocal, done carefully
public final class TenantContext {
    private static final ThreadLocal<String> TENANT = new ThreadLocal<>();
    public static void set(String t) { TENANT.set(t); }
    public static String get() { return TENANT.get(); }
    public static void clear() { TENANT.remove(); }
}
// in a filter
try { TenantContext.set(req.getHeader("X-Tenant")); chain.doFilter(req, res); }
finally { TenantContext.clear(); }

// propagate to @Async tasks
@Bean TaskDecorator tenantDecorator() {
    return task -> { String t = TenantContext.get(); return () -> {
        try { TenantContext.set(t); task.run(); } finally { TenantContext.clear(); } }; };
}

// ScopedValue (Java 25; preview in 21 to 24)
static final ScopedValue<String> TENANT_ID = ScopedValue.newInstance();

void handle(Request req) {
    ScopedValue.where(TENANT_ID, req.tenant()).run(() -> service.process(req));   // unbound automatically after
}
void deepInside() { String tenant = TENANT_ID.get(); /* read-only */ }
```

## Pitfalls & production gotchas

- **Missing `remove()`** leaks one request's user or tenant into another request on the same pooled thread: a security bug, not just a leak.
- **Async hops lose context**, so `@Async` code runs without the security context or MDC.
- **`InheritableThreadLocal` with pools** copies values only when a thread is created, so pooled threads carry whatever was there first.
- **Large per-thread caches** with virtual threads multiply memory.
- **Hidden dependencies.** Code that silently reads a `ThreadLocal` is hard to test and reuse; keep its use at the edges.

## Interview angle

> **What is a `ThreadLocal` and what's the main risk?** A per-thread variable; on pooled threads, forgetting to remove it leaks data between tasks.
>
> **How does Spring Security know the current user in a service method?** `SecurityContextHolder`, a `ThreadLocal` populated by the security filter chain.
>
> **How do scoped values differ from `ThreadLocal`?** Immutable, bound for a bounded scope, automatically cleaned up, cheap with virtual threads, and inherited by structured subtasks.

## My notes

<p class="empty">Nothing here yet.</p>
