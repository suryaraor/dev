---
layout: concept
track: java
n: 14
slug: collectors
title: "Collectors: Grouping, Partitioning & Joining"
gist: "Turn a stream into maps, groups, counts, sums and strings with ready-made collectors."
layers: [service]
permalink: /java/collectors/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A stream's most powerful ending is `collect`, which gathers elements into a result. The built-in **collectors** handle the common cases in one line: count orders per status, sum revenue per customer, split orders into big and small, join names into a comma-separated string.

Collectors compose: `groupingBy` takes a second collector describing what to do inside each group, so "average order value per region per month" is a short, readable expression instead of nested loops and maps.

**Words you'll meet below**

- **Collector**: a recipe for accumulating stream elements into a result.
- **`groupingBy`**: builds a `Map` from a key function to the elements (or a downstream result) for that key.
- **`partitioningBy`**: splits elements into a `Map<Boolean, ...>` by a predicate.
- **Downstream collector**: the collector applied to each group, such as `counting()` or `summingInt`.
- **`toMap`**: builds a map from key and value functions, with an optional merge function for duplicate keys.
- **`teeing`**: runs two collectors and combines their results (Java 12).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Grouping and aggregating is the `GROUP BY` of SQL and the group-by of [tidy data](https://suryarao.in/msds/pds/tidy-data/) in pandas and dplyr. In Java, doing it in memory with collectors is right for small to medium result sets; for large data, push the aggregation into the database.

**In this track.** Collectors are the terminal end of [streams]({{ site.baseurl }}/java/streams/), built from [lambdas]({{ site.baseurl }}/java/lambdas/), and they produce [collections]({{ site.baseurl }}/java/collections/), often `EnumMap`s keyed by [enums]({{ site.baseurl }}/java/enums/).

**Where it shows up.** Building lookup maps by id, report endpoints, de-duplicating, and grouping query results for a UI. If you find yourself grouping 500,000 rows in memory, a database query with `group by` (see [JPQL]({{ site.baseurl }}/jpa/queries/)) is the better tool.

</details>

## The idea

- `toMap(k, v)` throws `IllegalStateException` on duplicate keys; pass a merge function `(a, b) -> a` to resolve them.
- `groupingBy(classifier)` returns `Map<K, List<T>>`; add a downstream collector for counts, sums, sets or nested groups. Pass a map factory (`TreeMap::new`, `() -> new EnumMap<>(Status.class)`) for ordering.
- Downstream helpers: `counting`, `summingLong`, `averagingDouble`, `mapping`, `filtering`, `flatMapping`, `reducing`, `maxBy`, `collectingAndThen`.
- `joining(", ", "[", "]")` concatenates strings efficiently.
- `teeing` computes two aggregates in one pass.

## In code

```java
Map<Long, Customer> byId = customers.stream()
        .collect(Collectors.toMap(Customer::id, Function.identity()));

Map<Status, Long> countByStatus = orders.stream()
        .collect(Collectors.groupingBy(Order::status, () -> new EnumMap<>(Status.class), Collectors.counting()));

Map<String, BigDecimal> revenueByRegion = orders.stream()
        .collect(Collectors.groupingBy(o -> o.customer().region(),
                 TreeMap::new,
                 Collectors.reducing(BigDecimal.ZERO, Order::total, BigDecimal::add)));

Map<Boolean, List<Order>> bigAndSmall = orders.stream()
        .collect(Collectors.partitioningBy(o -> o.total().compareTo(THOUSAND) >= 0));

Map<String, Set<String>> skusByCustomer = orders.stream()
        .collect(Collectors.groupingBy(o -> o.customer().email(),
                 Collectors.flatMapping(o -> o.lines().stream().map(Line::sku), Collectors.toSet())));

String csv = names.stream().collect(Collectors.joining(","));

record MinMax(Optional<Order> min, Optional<Order> max) { }
MinMax range = orders.stream().collect(Collectors.teeing(
        Collectors.minBy(Comparator.comparing(Order::total)),
        Collectors.maxBy(Comparator.comparing(Order::total)),
        MinMax::new));
```

## Pitfalls & production gotchas

- **Duplicate keys in `toMap`** crash at runtime the first time real data contains them. Decide the merge rule up front.
- **Null values** aren't allowed in `toMap` (it uses `HashMap.merge`); filter them or use a different collector.
- **Unordered results.** `groupingBy` returns a `HashMap`; pass `TreeMap::new` or `LinkedHashMap::new` if order matters for the API or tests.
- **Huge in-memory aggregations** belong in SQL.
- **Unreadable nesting.** Three levels of `groupingBy` deserve a small named method or a record for the key.

## Interview angle

> **`groupingBy` vs `partitioningBy`?** `groupingBy` uses any key; `partitioningBy` uses a boolean and always has both `true` and `false` entries.
>
> **What happens with duplicate keys in `Collectors.toMap`?** An `IllegalStateException`, unless you provide a merge function.
>
> **How do you count occurrences of each word?** `groupingBy(Function.identity(), counting())`.

## My notes

<p class="empty">Nothing here yet.</p>
