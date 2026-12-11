---
layout: concept
track: web
n: 12
slug: pinia
title: "State Management with Pinia"
gist: "Typed, shared stores for app-wide state like the current user, cart or cached reference data, with actions for changes."
layers: [client]
permalink: /web/pinia/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some state belongs to the whole app, not one component: the logged-in user, the shopping cart, feature flags, a cache of reference data. Passing it through props everywhere is painful, and module-level variables are hard to test and debug. **Pinia** is Vue's official store library for this.

A **store** is a reactive object with **state**, derived **getters** and **actions** (functions that change state, often calling APIs). Components use the store directly; Vue Devtools shows its state and history. With the setup syntax, a store looks just like a composable, except there's one shared instance.

**Words you'll meet below**

- **Store**: a shared, reactive container for state and logic, created with `defineStore`.
- **State / getters / actions**: data / derived values / functions that modify state.
- **Setup store**: a store written like a composable (refs, computed, functions).
- **`storeToRefs`**: destructure store state while keeping reactivity.
- **Server state vs client state**: data cached from APIs / UI state owned by the client.
- **TanStack Query (Vue Query)**: a library specialised in caching server state.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Pinia replaced Vuex as Vue's official store. Across frameworks, the trend is to keep global stores small and use dedicated tools (TanStack Query, SWR) for server data caching, invalidation and refetching, since most "global state" is really cached API data.

**In this track.** Stores share [reactive]({{ site.baseurl }}/web/reactivity/) state that [composables]({{ site.baseurl }}/web/composables/) keep per component; actions make [API calls]({{ site.baseurl }}/web/api-calls/); the session store supports [auth]({{ site.baseurl }}/web/auth-in-spa/) and [router guards]({{ site.baseurl }}/web/vue-router/). Testing stores is in [frontend testing]({{ site.baseurl }}/web/testing-frontend/).

**Where it shows up.** `stores/session.ts`, `stores/cart.ts`, global notifications and toasts, and debates about what belongs in a store.

</details>

## The idea

- **Only truly shared state** goes in stores; local UI state stays in components.
- **Setup stores** for consistency with composables and best TypeScript inference.
- **Actions encapsulate changes** (including API calls); components don't modify store internals ad hoc.
- **`storeToRefs`** when destructuring state and getters in components.
- **Server data**: if you cache many API resources with invalidation needs, consider TanStack Query instead of hand-rolled caches in stores.
- **Reset on logout**: clear user-specific stores.

## In code

```typescript
// stores/cart.ts
import { defineStore } from 'pinia';
import { ref, computed } from 'vue';

export interface CartLine { sku: string; name: string; unitPrice: string; qty: number }

export const useCart = defineStore('cart', () => {
  const lines = ref<CartLine[]>([]);

  const count = computed(() => lines.value.reduce((n, l) => n + l.qty, 0));
  const subtotalCents = computed(() =>
    lines.value.reduce((sum, l) => sum + Math.round(Number(l.unitPrice) * 100) * l.qty, 0));   // integer cents

  function add(item: Omit<CartLine, 'qty'>, qty = 1) {
    const existing = lines.value.find(l => l.sku === item.sku);
    if (existing) existing.qty += qty; else lines.value.push({ ...item, qty });
  }
  function remove(sku: string) { lines.value = lines.value.filter(l => l.sku !== sku); }
  async function checkout() {
    const order = await api.placeOrder(lines.value.map(({ sku, qty }) => ({ sku, qty })));
    lines.value = [];
    return order;
  }
  function $reset() { lines.value = []; }

  return { lines, count, subtotalCents, add, remove, checkout, $reset };
});
```

```typescript
// in a component
const cart = useCart();
const { count, subtotalCents } = storeToRefs(cart);       // reactive refs
cart.add({ sku: 'TEA-001', name: 'Oolong', unitPrice: '8.50' });
```

## Pitfalls & production gotchas

- **Everything in the store**, including form drafts and toggle states.
- **Destructuring without `storeToRefs`**, losing reactivity.
- **Floating-point money totals** in getters; work in integer cents or a decimal library, and let the server compute final totals.
- **Stale cached server data** with no invalidation strategy.
- **Not clearing stores on logout**, leaking one user's data to the next on a shared device.

## Interview angle

> **When do you need a store like Pinia?** For state shared across many components or routes, such as the session, cart or app-wide settings.
>
> **Setup stores vs option stores?** Setup stores use refs, computed and functions like a composable; option stores declare state, getters and actions objects. Both work; setup stores type more naturally.
>
> **Server state vs client state?** Server state is cached API data needing refetching and invalidation; client state is owned by the UI. Specialised tools handle server state better than generic stores.

## My notes

<p class="empty">Nothing here yet.</p>
