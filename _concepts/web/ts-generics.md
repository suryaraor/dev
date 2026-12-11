---
layout: concept
track: web
n: 3
slug: ts-generics
title: "Generics & Utility Types"
gist: "Write reusable typed code with generics, and derive types from types with Partial, Pick, Omit, Record and friends."
layers: [client]
permalink: /web/ts-generics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Generics** in TypeScript look like Java's: `Array<T>`, `Promise<T>`, `function first<T>(items: T[]): T`. They let one function or type work with many types while keeping type safety. They're also more powerful: you can constrain them, infer them from arguments, and compute new types from them.

That power shows up in **utility types**, built-in generics that transform other types. `Partial<Customer>` makes every field optional (great for a patch form). `Pick<Order, 'id' | 'total'>` keeps just some fields. `Record<string, number>` is a typed map. Instead of hand-writing near-duplicate interfaces, you derive them.

**Words you'll meet below**

- **Type parameter**: a placeholder type, such as `T` in `function wrap<T>`.
- **Constraint**: limiting a type parameter, such as `T extends { id: string }`.
- **`keyof`**: the union of a type's property names.
- **Indexed access**: a property's type, such as `Order['status']`.
- **Utility types**: `Partial`, `Required`, `Readonly`, `Pick`, `Omit`, `Record`, `ReturnType`, `Awaited`.
- **Mapped / conditional types**: types computed by iterating keys / choosing by condition.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** TypeScript's type system is unusually expressive (it's even Turing-complete), which lets libraries like Vue, Pinia and Zod infer precise types from your code. Application code rarely needs advanced type-level programming; knowing the utility types covers most needs.

**In this track.** Generics make [API clients]({{ site.baseurl }}/web/api-calls/), [composables]({{ site.baseurl }}/web/composables/) and [stores]({{ site.baseurl }}/web/pinia/) typed; they extend [TypeScript basics]({{ site.baseurl }}/web/ts-basics/) and [unions]({{ site.baseurl }}/web/ts-narrowing/). Compare Java's [generics]({{ site.baseurl }}/java/generics/), which are invariant and erased differently.

**Where it shows up.** Typed fetch wrappers, `defineProps` and `defineEmits`, `ref<T>()`, form models derived from DTOs, and generated API clients.

</details>

## The idea

- **Infer from arguments**: callers rarely need to write `<T>` explicitly.
- **Constrain** when you use properties: `T extends { id: string }`.
- **Derive types** instead of duplicating: forms from DTOs, list items from API responses.
- **`as const`** turns object and array literals into precise readonly literal types, useful for option lists.
- **`satisfies`** checks a value against a type while keeping its precise inferred type.
- **Keep type gymnastics in libraries**; application types should be readable.

## In code

```typescript
// a typed fetch helper: T is chosen by the caller, inferred at the call site
async function getJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, { ...init, headers: { Accept: 'application/json', ...init?.headers } });
  if (!res.ok) throw await res.json();
  return res.json() as Promise<T>;
}
const orders = await getJson<OrderView[]>('/api/orders');

// constrained generic
function byId<T extends { id: string }>(items: T[]): Record<string, T> {
  return Object.fromEntries(items.map(i => [i.id, i]));
}

// derived types
type OrderSummary = Pick<OrderView, 'id' | 'status' | 'total'>;
type CustomerPatch = Partial<Omit<Customer, 'id' | 'createdAt'>>;      // editable fields, all optional
type StatusCounts = Record<OrderStatus, number>;

// option lists with as const and satisfies
const STATUS_LABELS = {
  OPEN: 'Open', PAID: 'Paid', SHIPPED: 'Shipped', CANCELLED: 'Cancelled',
} as const satisfies Record<OrderStatus, string>;                         // compile error if a status is missing
```

## Pitfalls & production gotchas

- **Generic functions that just cast** (`as T`) give a false sense of safety for API data.
- **Overusing advanced types**, making errors unreadable for the team.
- **`Partial` everywhere**, losing required-field guarantees.
- **Duplicated interfaces** drifting from the backend DTOs; generate from OpenAPI.

## Interview angle

> **What does `Partial<T>` do?** Produces a type with all properties of `T` made optional.
>
> **`Pick` vs `Omit`?** `Pick` keeps listed properties; `Omit` keeps all except the listed ones.
>
> **What does `satisfies` add over a type annotation?** It checks conformance while preserving the value's more precise inferred type.

## My notes

<p class="empty">Nothing here yet.</p>
