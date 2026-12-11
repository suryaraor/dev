---
layout: concept
track: web
n: 2
slug: ts-narrowing
title: "Unions, Narrowing & Discriminated Unions"
gist: "Model \"one of several shapes\" precisely and let control flow narrow the type, so impossible states don't compile."
layers: [client]
permalink: /web/ts-narrowing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A value in a UI is often one of several things: a request is loading, succeeded with data, or failed with an error. In Java you might use a class hierarchy or a few nullable fields. TypeScript's **union types** say it directly: `Loading | Success | Failure`.

**Narrowing** is how you then work with a union: after `if (state.kind === 'success')`, the compiler knows `state` has `data`. With a shared tag property, these become **discriminated unions**, TypeScript's version of Java's sealed interfaces with pattern matching. They make impossible states (loading *and* failed, data *and* error) unrepresentable.

**Words you'll meet below**

- **Union type**: a value that may be one of several types, `A | B`.
- **Literal type**: an exact value as a type, such as `'PAID'` or `404`.
- **Narrowing**: refining a type through checks (`typeof`, `in`, equality, `instanceof`).
- **Discriminated union**: union members sharing a literal tag property.
- **Exhaustiveness check**: making the compiler error if a case is unhandled (`never`).
- **Type guard**: a function returning `value is T`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Algebraic data types come from functional languages (ML, Haskell); TypeScript, Rust, Kotlin and modern Java ([sealed types]({{ site.baseurl }}/java/sealed-types/) and [pattern matching]({{ site.baseurl }}/java/pattern-matching/)) all support them. They're one of the most effective tools for UI state.

**In this track.** They build on [TypeScript basics]({{ site.baseurl }}/web/ts-basics/) and pair with [generics]({{ site.baseurl }}/web/ts-generics/); they model request state in [API calls]({{ site.baseurl }}/web/api-calls/) and store state in [Pinia]({{ site.baseurl }}/web/pinia/).

**Where it shows up.** Loading/error/data state in components, API error types, form field states, and event payloads in WebSocket or SSE handlers.

</details>

## The idea

- **Tag every variant** with a literal `kind` (or `status`, `type`) field.
- **Switch on the tag**; TypeScript narrows in each branch.
- **Exhaustiveness:** assign the value to `never` in the default branch so adding a variant breaks the build until handled.
- **Avoid boolean soup** (`isLoading`, `isError`, `data`, `error` as separate fields) that allows contradictory combinations.
- **Custom type guards** for checks the compiler can't infer (validating unknown JSON).
- **Optional chaining and nullish coalescing** (`a?.b ?? 'default'`) for optional data.

## In code

```typescript
type RemoteData<T> =
  | { kind: 'idle' }
  | { kind: 'loading' }
  | { kind: 'success'; data: T }
  | { kind: 'failure'; error: ProblemDetail };

interface ProblemDetail { type: string; title: string; status: number; detail?: string }

function describe(state: RemoteData<OrderView[]>): string {
  switch (state.kind) {
    case 'idle':    return '';
    case 'loading': return 'Loading orders...';
    case 'success': return `${state.data.length} orders`;            // data available here only
    case 'failure': return state.error.title;                        // error available here only
    default: {
      const unreachable: never = state;                              // compile error if a case is missing
      return unreachable;
    }
  }
}

// a type guard for unknown JSON
function isProblem(x: unknown): x is ProblemDetail {
  return typeof x === 'object' && x !== null && 'status' in x && 'title' in x;
}

const city = order.shipTo?.city ?? 'Unknown';
```

## Pitfalls & production gotchas

- **Separate boolean flags** allowing "loading and error" at the same time.
- **Missing exhaustiveness checks**, so a new status silently falls through.
- **Narrowing lost in callbacks**: a narrowed variable used inside a later closure may be widened again; copy it to a `const`.
- **`||` instead of `??`**, replacing valid `0` or `''` with defaults.

## Interview angle

> **What is a discriminated union?** A union whose members share a literal tag property, letting the compiler narrow to the right member by checking the tag.
>
> **How do you make sure every case of a union is handled?** Use a `switch` and assign the value to `never` in the default branch.
>
> **What's the TypeScript equivalent of Java's sealed interfaces with pattern matching?** Discriminated unions with narrowing.

## My notes

<p class="empty">Nothing here yet.</p>
