---
layout: concept
track: test
n: 4
slug: assertj
title: "Fluent Assertions with AssertJ"
gist: "Readable, chainable assertions with precise failure messages for objects, collections, exceptions and more."
layers: [service]
permalink: /test/assertj/
---

<div class="intro" markdown="1">

**New to this? Start here.**

JUnit's own assertions (`assertEquals(expected, actual)`) work, but they read backwards, get awkward for collections, and produce vague failure messages. **AssertJ** offers a fluent alternative: `assertThat(order.lines()).hasSize(2).extracting(Line::sku).containsExactly("TEA-001", "CUP-003")`.

Good assertions matter more than they seem. When a test fails in CI at 6 p.m., the failure message is the first and often only clue. AssertJ's messages show what was expected, what was found, and where they differ, and its API makes it natural to assert on exactly what the test cares about.

**Words you'll meet below**

- **`assertThat`**: the entry point to AssertJ's fluent API.
- **`extracting`**: map elements to fields before asserting.
- **`containsExactly` / `containsExactlyInAnyOrder`**: precise collection content checks.
- **`usingRecursiveComparison`**: field-by-field comparison of object graphs.
- **`assertThatThrownBy`**: fluent exception assertions.
- **Soft assertions**: collect several failures before reporting.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** AssertJ (successor of FEST-Assert) is included in `spring-boot-starter-test` and is the de facto assertion library in Spring projects. Hamcrest is the older matcher-based alternative, still used by MockMvc's matchers.

**In this track.** Assertions are used with [JUnit 5]({{ site.baseurl }}/test/junit5/), [parameterised tests]({{ site.baseurl }}/test/parameterized-tests/), and in [Spring tests]({{ site.baseurl }}/test/spring-boot-tests/). Comparing [BigDecimal]({{ site.baseurl }}/java/bigdecimal/) and [records]({{ site.baseurl }}/java/records/) has specific helpers.

**Where it shows up.** Every assertion in a modern Spring codebase, and the difference between a five-second and a fifty-minute diagnosis when a test fails.

</details>

## The idea

- **Assert on behaviour, specifically**: the fields that matter, not entire objects by default.
- **Collections:** `containsExactly` (order matters), `containsExactlyInAnyOrder`, `extracting` with tuples for several fields.
- **Objects:** `usingRecursiveComparison().ignoringFields("id", "createdAt")` instead of `equals` overrides for tests.
- **BigDecimal:** `isEqualByComparingTo` ignores scale (8.5 vs 8.50).
- **Exceptions:** `assertThatThrownBy(...).isInstanceOf(...).hasMessageContaining(...)`.
- **Soft assertions** when checking several independent properties of one result.
- **`as("description")`** to add context to failures.

## In code

```java
assertThat(order.lines())
    .hasSize(2)
    .extracting(Line::sku, Line::qty)
    .containsExactly(tuple("TEA-001", 2), tuple("CUP-003", 1));

assertThat(order.total()).isEqualByComparingTo("29.00");

assertThat(saved)
    .usingRecursiveComparison()
    .ignoringFields("id", "createdAt", "version")
    .isEqualTo(expectedOrder);

assertThatThrownBy(() -> order.pay(BigDecimal.ZERO))
    .isInstanceOf(IllegalStateException.class)
    .hasMessageContaining("no lines");

assertThat(response.headers().getFirst("Location")).as("Location header").startsWith("/api/orders/");

SoftAssertions.assertSoftly(s -> {
    s.assertThat(view.status()).isEqualTo("PAID");
    s.assertThat(view.total().amount()).isEqualTo("29.00");
    s.assertThat(view.lines()).hasSize(2);
});
```

```text
Expecting actual:
  [("TEA-001", 2), ("CUP-004", 1)]
to contain exactly (and in same order):
  [("TEA-001", 2), ("CUP-003", 1)]
but some elements were not found:
  [("CUP-003", 1)]
```

## Pitfalls & production gotchas

- **`assertThat(x)` without a following assertion** (asserts nothing); static analysis can catch it.
- **`isEqualTo` on BigDecimal** failing on scale differences.
- **Recursive comparison on huge graphs** hiding which part matters.
- **Asserting on `toString()` output**, brittle and unclear.

## Interview angle

> **Why use AssertJ over JUnit assertions?** Fluent, discoverable API, rich collection and object assertions, and much clearer failure messages.
>
> **How do you compare two objects ignoring generated fields?** `usingRecursiveComparison().ignoringFields(...)`.
>
> **How do you compare BigDecimals in assertions?** With `isEqualByComparingTo`, which uses `compareTo` and ignores scale.

## My notes

<p class="empty">Nothing here yet.</p>
