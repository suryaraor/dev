---
layout: concept
track: java
n: 13
slug: streams
title: "Streams"
gist: "Declarative pipelines over collections: filter, map and reduce lazily, in one readable chain."
layers: [service]
permalink: /java/streams/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A lot of code loops over a collection to pick some items, transform them and combine the results: "the emails of customers with open orders over 100 dollars". Written as loops, the intent gets lost among index variables and temporary lists.

A **stream** describes that work as a pipeline: start from a source, chain operations like `filter` and `map`, and finish with a terminal operation like `toList()` or `sum()`. Streams are **lazy**: nothing runs until the terminal operation, and then each element flows through the whole pipeline in one pass.

**Words you'll meet below**

- **Source**: where elements come from, such as `list.stream()`, `Stream.of`, `IntStream.range`, `Files.lines`.
- **Intermediate operation**: returns a new stream (`filter`, `map`, `flatMap`, `sorted`, `distinct`, `limit`).
- **Terminal operation**: produces a result or side effect and closes the stream (`toList`, `collect`, `reduce`, `count`, `forEach`).
- **Lazy evaluation**: work happens only when a terminal operation pulls elements.
- **Short-circuiting**: operations like `findFirst`, `anyMatch` and `limit` that can stop early.
- **Primitive stream**: `IntStream`, `LongStream`, `DoubleStream`, which avoid boxing and add `sum`, `average`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Streams bring the map, filter and reduce style of functional programming, LINQ in C# and collection pipelines in Kotlin and JavaScript, to Java. The same pipeline model scales up to big-data tools like Spark and Kafka Streams, where the operations run across a cluster.

**In this track.** Streams take [lambdas]({{ site.baseurl }}/java/lambdas/) and [method references]({{ site.baseurl }}/java/lambdas/) as their operations, consume [collections]({{ site.baseurl }}/java/collections/), and finish with [collectors]({{ site.baseurl }}/java/collectors/). `findFirst` and `max` return [`Optional`]({{ site.baseurl }}/java/optional/).

**Where it shows up.** Mapping entities to DTOs, filtering and grouping query results in services, parsing files line by line, and turning a `Stream` from a Spring Data repository into a processing pipeline (see [repositories]({{ site.baseurl }}/jpa/spring-data-repos/)).

</details>

## The idea

- A stream is **single use**: after a terminal operation it can't be reused.
- Intermediate operations are fused: `filter` then `map` then `findFirst` processes elements one at a time and stops at the first match.
- `toList()` (Java 16) returns an unmodifiable list; `collect(Collectors.toList())` returns a mutable one.
- `flatMap` flattens nested structure: orders to lines.
- `mapMulti`, `takeWhile`, `dropWhile`, `iterate` with a predicate, and `Stream.ofNullable` cover common edge cases.
- **Parallel streams** split work across the common fork-join pool. Useful only for large, CPU-bound work with no shared state; rarely right in a web server.

## In code

```java
List<String> emails = customers.stream()
        .filter(c -> c.orders().stream().anyMatch(o -> o.isOpen() && o.total().compareTo(HUNDRED) > 0))
        .map(Customer::email)
        .distinct()
        .sorted()
        .toList();

BigDecimal revenue = orders.stream()
        .map(Order::total)
        .reduce(BigDecimal.ZERO, BigDecimal::add);

int units = orders.stream()
        .flatMap(o -> o.lines().stream())
        .mapToInt(Line::qty)
        .sum();

try (Stream<String> lines = Files.lines(Path.of("prices.csv"))) {     // closes the file
    lines.skip(1).map(PriceRow::parse).forEach(repo::upsert);
}

Optional<Order> firstBig = orders.stream().filter(o -> o.total().compareTo(THOUSAND) > 0).findFirst();
```

## Pitfalls & production gotchas

- **Side effects in `map` or `filter`** (adding to an outside list, calling a database) make pipelines unpredictable, especially in parallel. Keep operations pure; use collectors to build results.
- **Parallel streams in a web app** share one common pool across all requests; one slow task starves the rest. Avoid them unless measured.
- **Streams from I/O** (`Files.lines`, Spring Data `Stream<T>`) hold resources; use try-with-resources.
- **`peek` for logic**: it exists for debugging and may not run for every element.
- **Readability.** A 15-step stream with nested lambdas is worse than a loop. Streams are a tool, not a rule; a plain `for` loop is fine when it's clearer or when you need `break` and checked exceptions.

## Interview angle

> **Intermediate vs terminal operations?** Intermediate ones are lazy and return streams; a terminal one triggers execution and produces a result.
>
> **What does lazy evaluation buy you?** Single-pass processing, short-circuiting and infinite streams.
>
> **When would you use a parallel stream?** Large datasets, CPU-heavy stateless operations, no ordering constraints, outside a request-serving thread pool, and only after measuring.

## My notes

<p class="empty">Nothing here yet.</p>
