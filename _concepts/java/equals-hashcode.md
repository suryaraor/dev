---
layout: concept
track: java
n: 8
slug: equals-hashcode
title: "The equals & hashCode Contract"
gist: "Equal objects must have equal hash codes; break the rule and HashMaps and HashSets silently lose your data."
layers: [service]
permalink: /java/equals-hashcode/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Two `Customer` objects with the same id: are they the same customer? Java can't know unless you tell it. By default, `equals` checks whether two references point to the *same object in memory*, which is rarely what business code means.

When you override `equals` to compare values, you must also override `hashCode` so that equal objects produce the same hash code. Hash-based collections (`HashMap`, `HashSet`) look things up by hash code first, so if the two methods disagree, `set.contains(x)` can return `false` for an object that's right there.

**Words you'll meet below**

- **Identity**: being the same object (`==`).
- **Equality**: being equivalent by value (`equals`).
- **Hash code**: an `int` summarising an object, used to pick a bucket in a hash table.
- **Contract**: the rules `equals` and `hashCode` must follow (reflexive, symmetric, transitive, consistent).
- **`Comparable` consistency**: `compareTo` returning 0 exactly when `equals` is true.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every language with hash tables has the same rule: Python's `__eq__` and `__hash__`, C#'s `Equals` and `GetHashCode`. It is a direct consequence of how [hash tables](https://suryarao.in/msds/ds/hash-tables/) work: find the bucket by hash, then compare with equality inside it.

**In this track.** [Records]({{ site.baseurl }}/java/records/) generate a correct pair for you. The contract matters for every hash-based [collection]({{ site.baseurl }}/java/collections/) and for [immutability]({{ site.baseurl }}/java/immutability/): a key must not change while it's in a map. [Pattern matching]({{ site.baseurl }}/java/pattern-matching/) shortens the `instanceof` check inside `equals`.

**Where it shows up.** Map keys, de-duplication, caches, and especially JPA entities, whose ids change when they're saved (see [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/)).

</details>

## The idea

`equals` must be:

- **Reflexive:** `x.equals(x)`.
- **Symmetric:** `x.equals(y)` if and only if `y.equals(x)`.
- **Transitive:** if `x` equals `y` and `y` equals `z`, then `x` equals `z`.
- **Consistent:** same answer while the objects don't change; `x.equals(null)` is `false`.

`hashCode` must return the same value for equal objects. Unequal objects *may* share a hash code (that's a collision, merely slower). Use the same fields in both, and only immutable ones if the object will live in a hash collection.

## In code

```java
public final class Sku {
    private final String code;
    private final String region;

    public Sku(String code, String region) { this.code = code; this.region = region; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        return o instanceof Sku other
            && code.equals(other.code)
            && region.equals(other.region);
    }

    @Override
    public int hashCode() { return Objects.hash(code, region); }
}

// or simply:
public record Sku(String code, String region) { }

Set<Sku> seen = new HashSet<>();
seen.add(new Sku("A-1", "US"));
seen.contains(new Sku("A-1", "US"));   // true only because equals AND hashCode agree
```

## Pitfalls & production gotchas

- **Overriding only `equals`.** Equal objects land in different buckets; `HashSet` holds duplicates and `contains` fails.
- **Mutable fields in `hashCode`.** Change one while the object is in a set and it can't be found or removed.
- **`getClass()` vs `instanceof`.** `instanceof` allows subclasses to be equal to the parent, which can break symmetry if a subclass adds fields. Make value classes `final`, or use records.
- **`BigDecimal`**: `new BigDecimal("1.0").equals(new BigDecimal("1.00"))` is `false` (scale differs); use `compareTo` for numeric equality.
- **JPA entities**: a hash code based on a generated id changes after persist. See [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/).

## Interview angle

> **What's the contract between `equals` and `hashCode`?** Equal objects must have equal hash codes; the reverse isn't required.
>
> **What happens if you override `equals` but not `hashCode`?** Hash-based collections treat equal objects as different: duplicates in sets, failed lookups in maps.
>
> **Why should map keys be immutable?** A key whose hash changes after insertion sits in the wrong bucket and becomes unreachable.

## My notes

<p class="empty">Nothing here yet.</p>
