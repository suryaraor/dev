---
layout: concept
track: java
n: 4
slug: pattern-matching
title: "Pattern Matching & Switch Expressions"
gist: "Test a value's shape and pull out its parts in one step, in instanceof and in switch, with exhaustiveness checking."
layers: [service]
permalink: /java/pattern-matching/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Old Java code is full of "check the type, then cast": `if (obj instanceof String) { String s = (String) obj; ... }`. And old `switch` statements only worked on numbers, strings and enums, fell through by accident when you forgot a `break`, and couldn't return a value.

Modern Java fixes both. **Pattern matching** checks a type and binds a variable in one step: `if (obj instanceof String s)`. **Switch expressions** return a value, use arrows that never fall through, and since Java 21 can switch on any type using patterns, including taking records apart into their components.

**Words you'll meet below**

- **Type pattern**: `String s`, which matches a `String` and binds it to `s`.
- **Record pattern**: `Point(int x, int y)`, which matches a record and binds its components.
- **Guard**: a `when` condition attached to a case.
- **Switch expression**: a switch that produces a value, using `->` arms or `yield`.
- **Exhaustive switch**: one that covers every possible input, checked by the compiler.
- **Unnamed variable `_`**: a placeholder for a component you don't need (final in Java 22).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Pattern matching comes from functional languages (ML, Haskell, Scala, Rust) and is spreading through mainstream ones (C#, Python's `match`, Kotlin's `when`). It lets you write data-oriented code: model data with [records]({{ site.baseurl }}/java/records/) and [sealed types]({{ site.baseurl }}/java/sealed-types/), then write operations as switches over shapes, instead of scattering behaviour across class hierarchies.

**In this track.** It completes the trio with [records]({{ site.baseurl }}/java/records/) and [sealed types]({{ site.baseurl }}/java/sealed-types/). Switches over [enums]({{ site.baseurl }}/java/enums/) get the same arrow syntax and exhaustiveness. It also reduces `instanceof` chains in [`equals` methods]({{ site.baseurl }}/java/equals-hashcode/).

**Where it shows up.** Handling results and events, parsing and interpreting expressions, mapping exceptions to responses, and any long `if/else if instanceof` chain in older code.

</details>

## The idea

- `instanceof` with a pattern (Java 16): the variable is in scope where the test is known to be true, including after a negated early return.
- Switch expressions (Java 14): `->` arms, multiple labels (`case SAT, SUN ->`), `yield` inside blocks, and they must be exhaustive.
- Pattern matching for switch (Java 21): type patterns, record patterns (nested), guards with `when`, and `case null`.
- Order matters: more specific cases must come before general ones, or the compiler reports a dominated case.

## In code

```java
// instanceof pattern, with flow scoping
if (!(shape instanceof Circle c)) return 0;
return Math.PI * c.radius() * c.radius();

// switch expression over an enum
int days = switch (month) {
    case FEBRUARY -> leap ? 29 : 28;
    case APRIL, JUNE, SEPTEMBER, NOVEMBER -> 30;
    default -> 31;
};

// record patterns, nested, with guards
sealed interface Expr permits Num, Add, Mul { }
record Num(int v) implements Expr { }
record Add(Expr l, Expr r) implements Expr { }
record Mul(Expr l, Expr r) implements Expr { }

int eval(Expr e) {
    return switch (e) {
        case Num(int v) -> v;
        case Add(Num(int a), Num(int b)) -> a + b;          // nested pattern: a fast path
        case Add(Expr l, Expr r) -> eval(l) + eval(r);
        case Mul(Num n, Expr r) when n.v() == 0 -> 0;        // guard
        case Mul(Expr l, Expr r) -> eval(l) * eval(r);
    };
}

// null handled explicitly instead of throwing
String describe(Object o) {
    return switch (o) {
        case null -> "nothing";
        case Integer i when i > 0 -> "positive int";
        case Integer i -> "int";
        case String s -> "text of length " + s.length();
        default -> o.getClass().getSimpleName();
    };
}
```

## Pitfalls & production gotchas

- **Old switch on `null`** throws `NullPointerException`; only a `case null` arm handles it.
- **Statement vs expression.** An old-style `case X:` statement switch still falls through; prefer arrows everywhere.
- **`default` on sealed types** hides missing cases (see [sealed types]({{ site.baseurl }}/java/sealed-types/)).
- **Over-deep patterns** become hard to read; extract helper methods.
- **Unnamed patterns `_`** need Java 22, or `--enable-preview` on 21.

## Interview angle

> **What's the difference between a switch statement and a switch expression?** An expression yields a value, must be exhaustive, and arrow arms don't fall through.
>
> **What is a record pattern?** A pattern that matches a record and binds (or further matches) its components: `case Point(int x, int y)`.
>
> **How does pattern matching relate to the visitor pattern?** It replaces it: with sealed types and an exhaustive switch you get type-safe dispatch without `accept`/`visit` boilerplate.

## My notes

<p class="empty">Nothing here yet.</p>
