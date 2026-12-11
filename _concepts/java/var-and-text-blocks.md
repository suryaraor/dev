---
layout: concept
track: java
n: 5
slug: var-and-text-blocks
title: "var, Text Blocks & Modern String APIs"
gist: "Local type inference for less noise, multi-line string literals for SQL and JSON, and the String methods added since Java 11."
layers: [service]
permalink: /java/var-and-text-blocks/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Three small features that make everyday Java shorter and clearer.

`var` lets the compiler work out a local variable's type from its value: `var orders = new ArrayList<Order>()`. **Text blocks** are multi-line strings between triple quotes, so SQL, JSON and HTML no longer need `"\n" +` on every line. And the `String` class gained handy methods like `isBlank()`, `strip()`, `lines()`, `repeat()` and `formatted()`.

**Words you'll meet below**

- **Local variable type inference**: the compiler deducing a local variable's type from its initializer.
- **`var`**: a reserved type name for inferred local variables (not a keyword, not dynamic typing).
- **Text block**: a string literal written between `"""` delimiters.
- **Incidental whitespace**: the indentation the compiler strips from a text block.
- **`formatted()`**: an instance version of `String.format`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Most modern statically typed languages infer local types (C#'s `var`, Kotlin's `val`, TypeScript, Rust). Java added it in 10 without giving up static typing: `var` is still compile-time typed. Text blocks match the raw or multi-line strings of Python, Kotlin and JavaScript template literals.

**In this track.** They are small companions to [records]({{ site.baseurl }}/java/records/) and [pattern matching]({{ site.baseurl }}/java/pattern-matching/) in making Java less verbose. Use them with [lambdas]({{ site.baseurl }}/java/lambdas/) carefully, since `var` can't be used where the target type is needed.

**Where it shows up.** Native SQL in [Spring Data `@Query`]({{ site.baseurl }}/jpa/queries/), JSON in tests ([`MockMvc` bodies]({{ site.baseurl }}/boot/testing-slices/)), long log or error messages, and every local variable with a long generic type.

</details>

## The idea

`var`:

- Only for **local** variables with an initializer, `for` loops and try-with-resources. Not for fields, parameters or return types.
- The type is fixed at compile time: `var x = 1; x = "a";` doesn't compile.
- Use it when the type is obvious from the right-hand side; spell it out when it isn't.

Text blocks (Java 15):

- Start with `"""` and a newline. Indentation common to all lines (including the closing `"""`) is removed.
- `\` at line end joins lines; `\s` keeps a trailing space.
- They're ordinary `String`s: no interpolation. Use `formatted()` or, for SQL, bind parameters.

String API highlights: `isBlank`, `strip` (Unicode-aware `trim`), `lines()`, `repeat(n)`, `indent(n)`, `formatted(...)`, `chars()`, and `String.join`.

## In code

```java
var byCustomer = new HashMap<Long, List<Order>>();         // clear: type is on the right
for (var entry : byCustomer.entrySet()) { /* ... */ }

var result = service.process(cmd);                          // unclear: what type is this? spell it out

String sql = """
    select o.id, o.total
    from orders o
    where o.status = :status
      and o.created_at >= :since
    order by o.created_at desc
    """;

String json = """
    {"customerId": %d, "lines": []}
    """.formatted(customerId);

"  hello  ".strip();          // "hello"
"   ".isBlank();               // true
"a\nb\nc".lines().count();     // 3
"-".repeat(20);                // a separator line
```

## Pitfalls & production gotchas

- **`var` with diamond.** `var list = new ArrayList<>();` infers `ArrayList<Object>`. Give the type argument.
- **`var` hides intent** when the initializer is a method call; reviewers can't see the type.
- **Text blocks and SQL injection.** `formatted()` into SQL is still string concatenation; use bind parameters.
- **Trailing whitespace** in text blocks is stripped; use `\s` if it matters.
- **`trim()` vs `strip()`.** `trim` only removes ASCII spaces and control characters; `strip` handles all Unicode whitespace.

## Interview angle

> **Is `var` dynamic typing?** No; the type is inferred once at compile time and never changes.
>
> **Where can't you use `var`?** Fields, method parameters, return types, without an initializer, or with a `null` or lambda initializer.
>
> **How is indentation handled in a text block?** The minimum common indentation, including the closing delimiter's, is stripped.

## My notes

<p class="empty">Nothing here yet.</p>
