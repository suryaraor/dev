---
layout: concept
track: java
n: 10
slug: enums
title: "Enums"
gist: "A fixed set of named constants that are full objects: fields, methods, per-constant behaviour, and fast EnumMap and EnumSet."
layers: [service, repository]
permalink: /java/enums/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some values come from a short, fixed list: order statuses, days of the week, card networks. Using plain strings or ints for them invites typos ("SHIPED") and makes it impossible for the compiler to help.

An **enum** declares the list once: `enum Status { OPEN, PAID, SHIPPED, CANCELLED }`. Each constant is a real object, so you can give it fields and methods, and the compiler checks every use. Switches over enums can be exhaustive, and the special `EnumMap` and `EnumSet` collections are extremely fast.

**Words you'll meet below**

- **Enum constant**: one of the named values, a singleton instance of the enum class.
- **`values()` / `valueOf()`**: get all constants / look one up by name.
- **`ordinal()`**: a constant's position in the declaration, which you should almost never use.
- **Constant-specific body**: a method implemented differently by each constant.
- **`EnumSet` / `EnumMap`**: set and map implementations backed by bit vectors and arrays.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Most languages have enums, but Java's are unusually powerful: full classes with a fixed set of instances. They're also the recommended way to write a singleton. For cases that carry different data, [sealed types]({{ site.baseurl }}/java/sealed-types/) with records take over.

**In this track.** Enums work with the arrow syntax and exhaustiveness of [switch expressions]({{ site.baseurl }}/java/pattern-matching/), and they're [immutable]({{ site.baseurl }}/java/immutability/) by nature. Lambdas inside enum constants are a neat way to implement strategies (see [lambdas]({{ site.baseurl }}/java/lambdas/)).

**Where it shows up.** Status fields in entities (always mapped with `EnumType.STRING`, see [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/)), API values serialised by Jackson, feature flags and state machines.

</details>

## The idea

- An enum is a class: constructors (always private), fields, methods, interfaces.
- Constants can override methods (constant-specific bodies), which replaces switch statements spread across the code.
- `valueOf("X")` throws `IllegalArgumentException` for unknown names; handle input carefully.
- `EnumSet.of(A, B)` and `EnumMap` are the fastest set and map for enum keys and keep declaration order.
- A state machine can be expressed by giving each status its allowed transitions.

## In code

```java
public enum OrderStatus {
    OPEN, PAID, SHIPPED, DELIVERED, CANCELLED;

    private static final Map<OrderStatus, Set<OrderStatus>> NEXT = new EnumMap<>(Map.of(
        OPEN,     EnumSet.of(PAID, CANCELLED),
        PAID,     EnumSet.of(SHIPPED, CANCELLED),
        SHIPPED,  EnumSet.of(DELIVERED),
        DELIVERED, EnumSet.noneOf(OrderStatus.class),
        CANCELLED, EnumSet.noneOf(OrderStatus.class)));

    public boolean canMoveTo(OrderStatus target) { return NEXT.get(this).contains(target); }
}

public enum Shipping {
    STANDARD(new BigDecimal("4.99"), 5),
    EXPRESS(new BigDecimal("14.99"), 1) {
        @Override public boolean availableFor(Address a) { return a.country().equals("US"); }
    };

    private final BigDecimal fee;
    private final int days;
    Shipping(BigDecimal fee, int days) { this.fee = fee; this.days = days; }
    public BigDecimal fee() { return fee; }
    public boolean availableFor(Address a) { return true; }
}
```

## Pitfalls & production gotchas

- **Persisting `ordinal()`** (JPA's default `EnumType.ORDINAL`) corrupts data when constants are reordered. Store names.
- **Renaming a constant** breaks stored data and API clients. Treat names as a contract; add a `code` field if names need to change.
- **`valueOf` on user input** throws on unknown values; map errors to a 400.
- **Unknown values from other services.** A new constant added upstream makes Jackson fail on your side; consider `READ_UNKNOWN_ENUM_VALUES_USING_DEFAULT_VALUE` with a `@JsonEnumDefaultValue`.
- **Huge enums of configuration data** belong in a table or config, not code.

## Interview angle

> **Why are enums good singletons?** The JVM guarantees one instance per constant, including through serialization and reflection.
>
> **Why avoid `ordinal()`?** It depends on declaration order, so any reordering changes the meaning of stored values.
>
> **What are `EnumSet` and `EnumMap`?** Specialised collections backed by bit vectors and arrays: compact, fast and ordered.

## My notes

<p class="empty">Nothing here yet.</p>
