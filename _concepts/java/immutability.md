---
layout: concept
track: java
n: 9
slug: immutability
title: "Immutability & Value Objects"
gist: "Objects that never change after construction are thread-safe, easy to share and easy to reason about."
layers: [service]
permalink: /java/immutability/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An **immutable** object can't change once it's built. `String`, `Integer`, `LocalDate` and `BigDecimal` all work this way: `date.plusDays(1)` doesn't change `date`, it returns a new one.

That sounds wasteful, but it removes whole categories of bugs. Nobody can modify your object behind your back, it's automatically safe to share between threads, it can be cached and used as a map key, and you only validate it once, in the constructor. Modern Java makes immutable classes cheap to write with [records]({{ site.baseurl }}/java/records/) and the immutable collection factories.

**Words you'll meet below**

- **Immutable**: state can't change after construction.
- **Value object**: an object defined by its values (money, an address, a date range) rather than an identity.
- **Defensive copy**: copying a mutable input or output so outside code can't change your internals.
- **Wither**: a method returning a modified copy, such as `withQuantity(5)`.
- **Safe publication**: making an object's state visible to other threads correctly; final fields guarantee it.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Immutability is central to functional programming and to concurrent systems: shared mutable state is the root of most race conditions. Domain-driven design calls immutable domain concepts **value objects**. Frontend state management (Redux, Vue's patterns) and event sourcing rely on it too.

**In this track.** [Records]({{ site.baseurl }}/java/records/) are the easiest way to write immutable types; [collections]({{ site.baseurl }}/java/collections/) offer `List.of` and `copyOf`. Immutable keys keep the [hashCode contract]({{ site.baseurl }}/java/equals-hashcode/) safe, and [streams]({{ site.baseurl }}/java/streams/) encourage building new values instead of mutating old ones.

**Where it shows up.** DTOs, configuration objects, event payloads, cache values (see [caching]({{ site.baseurl }}/boot/caching/)), and anything shared between threads, such as singleton Spring beans.

</details>

## The idea

To make a class immutable:

1. Make fields `private final`.
2. Don't provide setters; provide withers that return new instances.
3. Make the class `final` (or use a record) so subclasses can't add mutability.
4. **Defensively copy** mutable inputs in the constructor and never hand out internal mutable objects.
5. Validate in the constructor, so an invalid instance can never exist.

Final fields also give thread-safety guarantees: once the constructor finishes, other threads see the fields correctly without synchronization.

## In code

```java
public record DateRange(LocalDate start, LocalDate end) {
    public DateRange {
        if (end.isBefore(start)) throw new IllegalArgumentException("end before start");
    }
    public boolean contains(LocalDate d) { return !d.isBefore(start) && !d.isAfter(end); }
    public DateRange withEnd(LocalDate newEnd) { return new DateRange(start, newEnd); }   // wither
    public long days() { return ChronoUnit.DAYS.between(start, end) + 1; }
}

public record Cart(String customerId, List<CartItem> items) {
    public Cart { items = List.copyOf(items); }                      // defensive and unmodifiable
    public Cart add(CartItem item) {
        var next = new ArrayList<>(items);
        next.add(item);
        return new Cart(customerId, next);
    }
}
```

## Pitfalls & production gotchas

- **Shallow immutability.** A final field holding an `ArrayList` can still be changed through it. Copy into an unmodifiable collection.
- **`Date` and `Calendar`** are mutable; use `java.time` (see [dates & times]({{ site.baseurl }}/java/date-time/)).
- **Leaking `this`** from a constructor (registering a listener, starting a thread) lets others see a half-built object.
- **Performance worries** are usually unfounded; allocation of short-lived objects is cheap on modern JVMs. Measure before optimising.
- **JPA entities** are a deliberate exception: they are mutable by design. Keep immutability for DTOs and value objects.

## Interview angle

> **How do you make a class immutable?** Final class, private final fields, no setters, defensive copies of mutable inputs and outputs, validation in the constructor.
>
> **Why is `String` immutable?** Security (strings used as class names, URLs, file paths), safe sharing and caching (the string pool), cached hash codes, and thread safety.
>
> **What's the advantage of immutable objects in concurrent code?** No shared mutable state, so no locks needed to read them.

## My notes

<p class="empty">Nothing here yet.</p>
