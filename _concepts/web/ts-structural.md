---
layout: concept
track: web
n: 4
slug: ts-structural
title: "Structural Typing: How TypeScript Differs from Java"
gist: "Types match by shape, not by name; classes are optional, null handling is explicit, and equality and numbers behave differently."
layers: [client]
permalink: /web/ts-structural/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In Java, a `Customer` is only a `Customer` if its class says so: types are **nominal**. In TypeScript, types are **structural**: any object with the right properties *is* a `Customer` as far as the compiler is concerned. You rarely write classes for data; you describe shapes with interfaces and pass plain objects around.

That's one of several differences that trip Java developers up. Others: `this` depends on how a function is called, `==` converts types (use `===`), there's one number type, objects are compared by reference with no `equals()`, and modules and imports work differently from packages.

**Words you'll meet below**

- **Structural typing**: compatibility by shape (properties and types).
- **Nominal typing**: compatibility by declared name and inheritance (Java).
- **Excess property check**: an error when an object literal has properties the type doesn't declare.
- **Branded type**: a trick to make structurally identical types incompatible, such as `OrderId` vs `CustomerId`.
- **`===`**: strict equality without type coercion.
- **ES modules**: `import` / `export` per file, the unit of code organisation.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Structural typing fits JavaScript, where objects are created ad hoc and passed around freely. Go's interfaces are structural too. Java's records and interfaces bring some of the same lightweight feel, but its type identity remains nominal.

**In this track.** This page completes the TypeScript basics ([basics]({{ site.baseurl }}/web/ts-basics/), [unions]({{ site.baseurl }}/web/ts-narrowing/), [generics]({{ site.baseurl }}/web/ts-generics/)) before Vue. Compare Java's [equals and hashCode]({{ site.baseurl }}/java/equals-hashcode/) and [immutability]({{ site.baseurl }}/java/immutability/).

**Where it shows up.** Passing API responses straight into components, mocking in tests (any object of the right shape works), mixing up ids of different entities, and equality bugs in watchers and sets.

</details>

## The idea

- **Shapes, not classes**: use interfaces or types for data; classes are optional (useful for things with behaviour and state).
- **Extra properties are allowed** when passing existing objects (only literals get excess-property errors).
- **Brand ids** when mixing them up would be costly: `type OrderId = string & { readonly __brand: 'OrderId' }`.
- **Equality:** `===` for primitives; objects compare by reference; write explicit comparison functions or compare ids.
- **Immutability:** `readonly` properties and `ReadonlyArray`; spread (`{ ...o, status: 'PAID' }`) to copy-and-change.
- **Arrow functions** keep `this` from the surrounding scope; prefer them for callbacks.
- **Numbers:** floating point everywhere; integer division needs `Math.trunc`.

## In code

```typescript
interface Named { name: string }
const product = { name: 'Oolong', sku: 'TEA-001', price: '8.50' };
function greet(x: Named) { return `Hello ${x.name}`; }
greet(product);                                   // OK: structurally a Named, extra props fine
// greet({ name: 'Oolong', sku: 'TEA-001' });     // error: excess property in an object literal

// branded ids prevent mix-ups between structurally identical strings
type OrderId = string & { readonly __brand: 'OrderId' };
type CustomerId = string & { readonly __brand: 'CustomerId' };
const asOrderId = (s: string) => s as OrderId;
function loadOrder(id: OrderId) { /* ... */ }
// loadOrder(customerId);                         // error: CustomerId isn't OrderId

// equality and copying
const a = { id: '1' }, b = { id: '1' };
a === b;                                          // false: different objects
const paid: OrderView = { ...order, status: 'PAID' };   // copy with a change, original untouched
'1' == 1;                                         // true (coercion): always use ===
0.1 + 0.2 === 0.3;                                // false: floating point, as in Java doubles
```

## Pitfalls & production gotchas

- **Java habits**: class hierarchies and getters for plain data, `==` comparisons, expecting `equals()`.
- **Mutating props or shared objects**, surprising other components.
- **Mixed-up ids** when everything is `string`.
- **Losing `this`** when passing a class method as a callback (`button.onclick = obj.method`).

## Interview angle

> **What is structural typing?** Type compatibility determined by an object's shape (its properties and their types), not by its declared name or class.
>
> **How do you compare two objects for equality in TypeScript?** By reference with `===`; for value equality, compare fields or ids explicitly (or use a deep-equal helper).
>
> **How can you stop two string id types being mixed up?** Branded (nominal-style) types such as `string & { __brand: 'OrderId' }`.

## My notes

<p class="empty">Nothing here yet.</p>
