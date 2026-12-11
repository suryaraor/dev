---
layout: concept
track: java
n: 3
slug: sealed-types
title: "Sealed Classes & Interfaces"
gist: "Declare exactly which classes may extend a type, so the compiler knows every case."
layers: [service]
permalink: /java/sealed-types/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Normally anyone can implement your interface or extend your class. That's flexible, but it means the compiler can never know all the possible kinds of, say, `Payment`. If you write code that handles card and bank payments, nothing warns you when someone adds a third kind.

A **sealed** type lists its permitted subtypes: `sealed interface Payment permits Card, BankTransfer`. No other class may implement it. Because the set is closed, a `switch` over a `Payment` can be checked for completeness: forget a case and the code doesn't compile.

**Words you'll meet below**

- **`sealed`**: only the classes named in `permits` may extend or implement this type.
- **`permits`**: the list of allowed direct subtypes.
- **`final` / `sealed` / `non-sealed`**: what each permitted subtype must declare: closed, further restricted, or open again.
- **Exhaustive**: covering every possible case, so no `default` branch is needed.
- **Algebraic data type**: a type defined as one of a fixed set of shapes, each carrying its own data.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Sealed hierarchies with records give Java the "sum types" that functional languages (Haskell, Scala, Rust's `enum`, Kotlin's `sealed class`) have long used to model domains precisely: a result is either a success or a failure, a shape is a circle or a square. Making illegal states unrepresentable is a core idea of modern domain modelling.

**In this track.** Sealed types are the other half of [records]({{ site.baseurl }}/java/records/), and together they make [pattern matching for switch]({{ site.baseurl }}/java/pattern-matching/) exhaustive. They're a more powerful version of [enums]({{ site.baseurl }}/java/enums/) when each case carries different data.

**Where it shows up.** Domain events, command results, API response variants, payment methods, and state machines. JPA can map a sealed hierarchy (see [inheritance mapping]({{ site.baseurl }}/jpa/inheritance/)), and Jackson can serialise one with type info.

</details>

## The idea

- Permitted subclasses must be in the same module (or the same package in the unnamed module).
- Each permitted subtype must be `final` (records are implicitly final), `sealed`, or `non-sealed`.
- If all subtypes are in the same file, the `permits` clause can be omitted.
- The payoff is in `switch`: with a sealed selector and patterns, the compiler checks exhaustiveness, and adding a new subtype breaks every switch that doesn't handle it. That's a feature.

## In code

```java
public sealed interface PaymentResult permits Approved, Declined, NeedsReview { }

public record Approved(String authCode) implements PaymentResult { }
public record Declined(String reason, boolean retryable) implements PaymentResult { }
public record NeedsReview(String caseId) implements PaymentResult { }

String message(PaymentResult r) {
    return switch (r) {                                   // no default: the compiler checks coverage
        case Approved a      -> "Paid, code " + a.authCode();
        case Declined d when d.retryable() -> "Declined, please retry: " + d.reason();
        case Declined d      -> "Declined: " + d.reason();
        case NeedsReview n   -> "Under review (" + n.caseId() + ")";
    };
}
```

Add `record Pending() implements PaymentResult` and `permits` it, and every switch like the one above stops compiling until it handles `Pending`.

## Pitfalls & production gotchas

- **`default` defeats the check.** A `default` branch in a switch over a sealed type compiles happily when new cases appear. Leave it out.
- **Across modules and libraries.** Sealed types are for hierarchies you own; a public library API that should be extended by users shouldn't be sealed.
- **Serialization.** Jackson needs `@JsonTypeInfo` and `@JsonSubTypes` (or `@JsonTypeInfo(use = DEDUCTION)`) to read a sealed interface back.
- **Separate compilation.** If a library adds a new permitted subtype, already-compiled switches throw `MatchException` at runtime for the new case.

## Interview angle

> **What problem do sealed classes solve?** They restrict who can extend a type, so the set of subtypes is known and switches over it can be checked for completeness.
>
> **What must a permitted subclass declare?** `final`, `sealed` or `non-sealed`.
>
> **Sealed interface or enum?** An enum when the cases carry the same (or no) data; a sealed interface with records when each case carries different data.

## My notes

<p class="empty">Nothing here yet.</p>
