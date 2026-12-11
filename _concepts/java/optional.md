---
layout: concept
track: java
n: 15
slug: optional
title: "Optional"
gist: "A return type that says \"there may be no value here\", forcing callers to handle the empty case instead of getting a NullPointerException."
layers: [service, repository]
permalink: /java/optional/
---

<div class="intro" markdown="1">

**New to this? Start here.**

`null` has been called the billion-dollar mistake: any reference might be `null`, nothing in the type tells you, and you find out with a `NullPointerException` in production.

**`Optional<T>`** makes absence explicit. A method returning `Optional<Customer>` is honest that there may be no customer, and the caller has to decide what to do: provide a default, throw a meaningful exception, or transform the value if present. It's meant for **return values**, not for fields or parameters.

**Words you'll meet below**

- **`Optional.of` / `ofNullable` / `empty`**: create an Optional with a value / maybe null / nothing.
- **`orElse` / `orElseGet` / `orElseThrow`**: unwrap with a default, a lazily computed default, or an exception.
- **`map` / `flatMap` / `filter`**: transform the value if present.
- **`ifPresent` / `ifPresentOrElse`**: run code depending on presence.
- **NPE**: `NullPointerException`; Java 14+ messages name exactly which reference was null.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Languages handle absence differently: Kotlin and TypeScript have nullable types checked by the compiler, Rust and Scala have `Option`, Haskell has `Maybe`. Java's `Optional` is a library type, so it helps at API boundaries but doesn't eliminate nulls. Annotations like JSpecify's `@Nullable` (used by Spring 7) add compile-time checking on top.

**In this track.** `Optional` is a small [generic]({{ site.baseurl }}/java/generics/) container with [lambda]({{ site.baseurl }}/java/lambdas/)-friendly methods, returned by [stream]({{ site.baseurl }}/java/streams/) operations like `findFirst` and `max`. For "one of several outcomes" rather than "maybe a value", use [sealed types]({{ site.baseurl }}/java/sealed-types/).

**Where it shows up.** Spring Data's `findById` returns `Optional<T>` (see [repositories]({{ site.baseurl }}/jpa/spring-data-repos/)), and `.orElseThrow(() -> new OrderNotFoundException(id))` is one of the most common lines in Spring services (see [exception handling]({{ site.baseurl }}/boot/exception-handling/)).

</details>

## The idea

- **Use for return types** where "no result" is a normal outcome.
- **Don't use for** fields, method parameters, collections (return an empty list instead) or in DTOs.
- **Don't call `get()`** without checking; `orElseThrow()` (no argument) does the same thing and says so.
- `orElse(x)` always evaluates `x`; `orElseGet(() -> x)` only when empty. Use `orElseGet` for anything expensive.
- `Optional` is a value-based class: don't synchronise on it or compare with `==`.

## In code

```java
public Optional<Customer> findByEmail(String email) {
    return Optional.ofNullable(cache.get(email)).or(() -> repo.findByEmail(email));
}

Customer c = customers.findById(id)
        .orElseThrow(() -> new CustomerNotFoundException(id));

String city = customers.findById(id)
        .map(Customer::address)
        .map(Address::city)
        .orElse("unknown");

BigDecimal limit = accounts.findById(id)
        .filter(Account::isActive)
        .map(Account::creditLimit)
        .orElseGet(this::defaultLimitFromConfig);      // only computed when empty

customers.findByEmail(email).ifPresentOrElse(
        existing -> log.info("already registered: {}", existing.id()),
        () -> customers.save(new Customer(email)));
```

## Pitfalls & production gotchas

- **`Optional` fields and parameters** add allocation and noise, and Jackson and JPA handle them poorly.
- **`isPresent()` then `get()`** is just a null check with extra steps; use `map`, `orElse*` or `ifPresent`.
- **`orElse(expensiveCall())`** runs the call even when a value is present.
- **Returning `null` from a method declared to return `Optional`** is the worst of both worlds.
- **`Optional<List<T>>`**: return an empty list instead.

## Interview angle

> **What is `Optional` for?** Return types where a result may legitimately be absent, making the absence explicit to callers.
>
> **`orElse` vs `orElseGet`?** `orElse` evaluates its argument eagerly; `orElseGet` calls the supplier only if empty.
>
> **Why not use `Optional` as a field type?** It's not serializable, adds overhead, and was designed for return values; a nullable field with clear documentation is simpler.

## My notes

<p class="empty">Nothing here yet.</p>
