---
layout: concept
track: java
n: 12
slug: lambdas
title: "Lambdas, Functional Interfaces & Method References"
gist: "Pass behaviour as a value: short anonymous functions that implement single-method interfaces."
layers: [service]
permalink: /java/lambdas/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Sometimes you want to hand a piece of behaviour to another method: "sort these orders *by date*", "retry this call", "run this when the user clicks". Before Java 8 that meant writing an anonymous inner class with lots of ceremony.

A **lambda** is a short anonymous function: `order -> order.total()`. It can be used anywhere Java expects a **functional interface**, an interface with one abstract method, such as `Comparator`, `Runnable` or `Function`. **Method references** like `Order::total` are an even shorter form when a method already does what you need.

**Words you'll meet below**

- **Lambda expression**: `(params) -> body`, an anonymous function.
- **Functional interface**: an interface with exactly one abstract method; `@FunctionalInterface` documents it.
- **Method reference**: `Type::method` or `object::method`, a lambda that just calls an existing method.
- **`Function`, `Predicate`, `Supplier`, `Consumer`**: the standard functional interfaces in `java.util.function`.
- **Effectively final**: a local variable never reassigned, which lambdas may capture.
- **Higher-order function**: a function that takes or returns functions.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Lambdas brought functional programming ideas into mainstream Java in 2014, years after C#, Scala and JavaScript had them. They made the [streams]({{ site.baseurl }}/java/streams/) API possible and changed how Java libraries are designed: callbacks, strategies and builders now take functions.

**In this track.** Lambdas implement [functional interfaces]({{ site.baseurl }}/java/interfaces/), drive [streams]({{ site.baseurl }}/java/streams/) and [collectors]({{ site.baseurl }}/java/collectors/), and appear in [`Optional`]({{ site.baseurl }}/java/optional/)'s `map` and `orElseGet`. Their parameter types follow the [generics]({{ site.baseurl }}/java/generics/) PECS rule.

**Where it shows up.** Spring Security configuration, `RestClient` error handlers, `TransactionTemplate.execute`, `Comparator.comparing` chains, `CompletableFuture` pipelines and event listeners.

</details>

## The idea

- Syntax: `x -> x * 2`, `(a, b) -> a + b`, `() -> new Order()`, `x -> { log(x); return x; }`.
- **Target typing:** a lambda has no type of its own; it takes the type of the functional interface expected where it appears.
- Lambdas can capture **effectively final** locals and any fields. `this` means the enclosing instance (unlike anonymous classes).
- Four kinds of method reference: static (`Integer::parseInt`), bound instance (`log::info`), unbound instance (`String::toUpperCase`), constructor (`ArrayList::new`).
- Prefer the standard interfaces in `java.util.function` and primitive specialisations (`IntPredicate`, `ToLongFunction`) to avoid boxing.

## In code

```java
List<Order> sorted = orders.stream()
        .sorted(Comparator.comparing(Order::createdAt).reversed()
                          .thenComparing(Order::id))
        .toList();

Predicate<Order> big = o -> o.total().compareTo(new BigDecimal("1000")) > 0;
Predicate<Order> open = o -> o.status() == Status.OPEN;
List<Order> bigOpen = orders.stream().filter(big.and(open)).toList();

// a small higher-order helper
static <T> T retry(int attempts, Supplier<T> call) {
    RuntimeException last = null;
    for (int i = 0; i < attempts; i++) {
        try { return call.get(); }
        catch (RuntimeException e) { last = e; }
    }
    throw last;
}
Quote q = retry(3, () -> carrier.quote(shipment));

// the strategy pattern without classes
Map<String, Function<BigDecimal, BigDecimal>> taxRules = Map.of(
        "TX", p -> p.multiply(new BigDecimal("1.0825")),
        "OR", Function.identity());
```

## Pitfalls & production gotchas

- **Checked exceptions** can't be thrown from `Function.apply`; wrap them or write your own functional interface that declares them.
- **Capturing mutable state** (a counter array, a list you add to) inside a parallel stream causes races.
- **Long multi-line lambdas** hide logic and make stack traces cryptic (`lambda$process$3`); extract a named method and use a method reference.
- **Boxing** in hot paths: `Function<Integer, Integer>` boxes every value; use `IntUnaryOperator`.
- **Serializing lambdas** is fragile; avoid it.

## Interview angle

> **What is a functional interface?** An interface with exactly one abstract method; lambdas and method references implement it.
>
> **Why must captured variables be effectively final?** The lambda captures their value, not the variable, and could run later or on another thread; allowing changes would be confusing and unsafe.
>
> **Lambda vs anonymous class?** Lambdas are shorter, don't create a new scope for `this`, and are implemented with `invokedynamic` instead of a class per use.

## My notes

<p class="empty">Nothing here yet.</p>
