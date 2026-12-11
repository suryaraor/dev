---
layout: concept
track: web
n: 1
slug: ts-basics
title: "TypeScript for Java Developers"
gist: "JavaScript plus a compile-time type system: inference, interfaces, strict mode, and the types that disappear at runtime."
layers: [client]
permalink: /web/ts-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**TypeScript** is JavaScript with types added. You write `.ts` files with type annotations; the compiler checks them and outputs plain JavaScript that runs in the browser. For a Java developer it feels familiar quickly: interfaces, classes, generics, enums, and an IDE that catches mistakes before you run anything.

The key difference: types exist **only at compile time**. At runtime it's just JavaScript, so a JSON response from your API isn't checked against your `Order` interface unless you validate it. And TypeScript's types are far more flexible than Java's: unions, literal types and inference cover patterns Java can't express.

**Words you'll meet below**

- **Type annotation**: declaring a type, such as `let total: number`.
- **Inference**: the compiler working out types you didn't write.
- **`interface` / `type`**: two ways to name an object shape (mostly interchangeable).
- **`strict` mode**: compiler settings that catch nulls, implicit `any` and more.
- **`any` vs `unknown`**: opt out of checking / must be narrowed before use.
- **Type erasure**: types removed from the emitted JavaScript.
- **`tsc` / `vue-tsc`**: the TypeScript compiler / its Vue-aware version.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Microsoft released TypeScript in 2012; it's now the default for serious frontend work and common on Node.js backends. Proposals to let JavaScript engines ignore type annotations, and Node.js's built-in type stripping, make TypeScript feel even more like "JavaScript with types".

**In this track.** Next: [narrowing and unions]({{ site.baseurl }}/web/ts-narrowing/), [generics]({{ site.baseurl }}/web/ts-generics/), and [structural typing]({{ site.baseurl }}/web/ts-structural/), the biggest mindset shift from Java. Then the [event loop]({{ site.baseurl }}/web/event-loop/) and Vue. Java-side parallels are in [generics]({{ site.baseurl }}/java/generics/) and [records]({{ site.baseurl }}/java/records/).

**Where it shows up.** Every `.ts` and `<script setup lang="ts">` file in the Vue app, types generated from your [OpenAPI]({{ site.baseurl }}/api/openapi/) spec, and CI type checks.

</details>

## The idea

- **Turn on `strict`** from day one; it enables null checks and bans implicit `any`.
- **Let inference work**: annotate function parameters and public return types; let locals infer.
- **Prefer `unknown` over `any`** for untrusted data, then narrow or validate.
- **Runtime validation** at the boundaries (API responses, local storage) with a schema library (Zod, Valibot) when correctness matters.
- **Primitive types are lowercase**: `string`, `number`, `boolean` (one `number` type: no int vs long; `bigint` exists for big integers).
- **`null` and `undefined`**: both exist; `undefined` means "not set", common for optional properties (`phone?: string`).
- **Enums:** prefer union string literals (`'OPEN' | 'PAID'`) or `as const` objects to TypeScript `enum`s.

## In code

```typescript
// types mirroring the Spring API's DTOs
export interface Money { amount: string; currency: string }        // decimals as strings
export type OrderStatus = 'OPEN' | 'PAID' | 'SHIPPED' | 'CANCELLED';

export interface OrderView {
  id: string;
  status: OrderStatus;
  total: Money;
  createdAt: string;            // ISO-8601; convert to Date where needed
  note?: string;                // optional: may be undefined
}

function formatMoney(m: Money): string {                             // parameter and return annotated
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: m.currency }).format(Number(m.amount));
}

const totals = orders.map(o => o.total);                             // inferred: Money[]

// unknown forces a check before use
function parseOrder(json: unknown): OrderView {
  if (typeof json === 'object' && json !== null && 'id' in json) return json as OrderView;   // or validate with Zod
  throw new Error('not an order');
}
```

```json
{
  "compilerOptions": {
    "target": "ES2022", "module": "ESNext", "moduleResolution": "Bundler",
    "strict": true, "noUncheckedIndexedAccess": true, "noImplicitOverride": true,
    "verbatimModuleSyntax": true, "skipLibCheck": true
  }
}
```

## Pitfalls & production gotchas

- **Trusting `as` casts** on API data; a cast is a promise to the compiler, not a check.
- **`any` spreading** through the codebase from one untyped library or response.
- **Numbers for money and large ids** (JavaScript numbers are doubles; precision ends at 2^53).
- **Dates as strings vs `Date` objects** mixed without a convention.
- **Type checks only in the IDE**: Vite doesn't type-check during builds; run `vue-tsc --noEmit` in CI.

## Interview angle

> **Do TypeScript types exist at runtime?** No; they're erased. Runtime checks need JavaScript code or a validation library.
>
> **`any` vs `unknown`?** `any` disables checking; `unknown` accepts anything but requires narrowing before use.
>
> **Why prefer union literal types to enums?** They're plain values at runtime, lighter, and work naturally with narrowing and JSON.

## My notes

<p class="empty">Nothing here yet.</p>
