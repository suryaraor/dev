---
layout: concept
track: java
n: 6
slug: generics
title: "Generics, Wildcards & Type Erasure"
gist: "Type parameters give compile-time safety for containers and APIs; wildcards make them flexible, and erasure explains their limits."
layers: [service]
permalink: /java/generics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Before generics, a `List` held `Object`s: you could put anything in and had to cast everything coming out, and a wrong cast failed at runtime. **Generics** let you write `List<Order>`, so the compiler checks what goes in and knows what comes out.

They also let you write your own reusable types and methods: a `Page<T>`, a `Result<T>`, a `max` method that works for anything comparable. The harder parts are **wildcards** (`? extends`, `? super`), which control what a method accepts, and **erasure**, the reason you can't write `new T()` or check `instanceof List<String>`.

**Words you'll meet below**

- **Type parameter**: a placeholder like `T` in `class Box<T>`.
- **Bounded type**: `T extends Comparable<T>`, restricting what `T` can be.
- **Wildcard**: `?`, an unknown type argument; `? extends X` and `? super X` bound it.
- **PECS**: "producer extends, consumer super", the rule for choosing wildcards.
- **Type erasure**: generic types are checked at compile time and removed from the bytecode.
- **Raw type**: a generic type used without type arguments, like plain `List`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Generics (parametric polymorphism) exist in C#, TypeScript, Rust, Go (since 1.18) and others. Java chose erasure in 2004 to stay compatible with existing bytecode; C# chose reified generics that exist at runtime. Project Valhalla is working on generics over primitive-like value types.

**In this track.** Every [collection]({{ site.baseurl }}/java/collections/) and [stream]({{ site.baseurl }}/java/streams/) API is generic, and `Function<? super T, ? extends R>` in [lambdas]({{ site.baseurl }}/java/lambdas/) is PECS in action. [`Optional<T>`]({{ site.baseurl }}/java/optional/) is a generic container.

**Where it shows up.** Spring's `JpaRepository<T, ID>` and `ResponseEntity<T>`, Jackson's `TypeReference<List<Order>>` (a workaround for erasure), and reading library signatures without getting lost.

</details>

## The idea

- **Invariance:** `List<Integer>` is **not** a `List<Number>`, even though `Integer` is a `Number`. Otherwise you could add a `Double` to a list of integers.
- **`? extends T`** (covariant): you can read `T`s out, but not add. Use it for **producers**.
- **`? super T`** (contravariant): you can add `T`s, but reading gives `Object`. Use it for **consumers**.
- **Erasure:** at runtime `List<String>` and `List<Order>` are both `List`. So no `new T()`, no `T[]`, no `instanceof List<String>`, and no overloads that differ only by type argument. Pass a `Class<T>` or `TypeReference` when runtime type is needed.

## In code

```java
public record Page<T>(List<T> items, int page, int size, long total) {
    public <R> Page<R> map(Function<? super T, ? extends R> f) {
        return new Page<>(items.stream().<R>map(f).toList(), page, size, total);
    }
}

// bounded type parameter
static <T extends Comparable<? super T>> T max(Collection<? extends T> xs) {
    Iterator<? extends T> it = xs.iterator();
    T best = it.next();
    while (it.hasNext()) { T x = it.next(); if (x.compareTo(best) > 0) best = x; }
    return best;
}

// PECS: copy from a producer into a consumer
static <T> void copy(List<? extends T> src, List<? super T> dst) { dst.addAll(src); }

List<Integer> ints = List.of(1, 2, 3);
List<Number> nums = new ArrayList<>();
copy(ints, nums);                                   // works thanks to the wildcards

// erasure workaround: keep the full type at runtime
List<Order> orders = mapper.readValue(json, new TypeReference<List<Order>>() { });
```

## Pitfalls & production gotchas

- **Raw types** switch off checking and spread unchecked warnings; never use them in new code.
- **Heap pollution** with generic varargs (`List<String>...`); mark safe methods `@SafeVarargs`.
- **Unchecked casts** like `(List<Order>) obj` aren't verified at runtime; the failure appears later, somewhere else.
- **Over-generic APIs.** Three type parameters with nested wildcards are unreadable; simplify the design.
- **Arrays and generics don't mix.** Arrays are covariant and reified; generics are invariant and erased. Prefer `List<T>`.

## Interview angle

> **What is type erasure?** The compiler checks generic types then removes them, inserting casts; runtime only sees raw types.
>
> **Explain PECS.** Use `? extends T` when a parameter produces `T`s for you to read, and `? super T` when it consumes `T`s you write into it.
>
> **Why isn't `List<Integer>` a subtype of `List<Number>`?** Because then you could add a `Double` to it through the `List<Number>` reference.

## My notes

<p class="empty">Nothing here yet.</p>
