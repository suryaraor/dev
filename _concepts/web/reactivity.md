---
layout: concept
track: web
n: 7
slug: reactivity
title: "Reactivity: ref, reactive, computed & watch"
gist: "Vue tracks which reactive values each piece of UI reads and re-runs exactly what depends on a value when it changes."
layers: [client]
permalink: /web/reactivity/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Vue's **reactivity system** is what makes declarative rendering work. When a template or `computed` reads a reactive value, Vue records the dependency. When that value changes, Vue re-runs exactly the things that depend on it: re-rendering the component, recomputing derived values, or triggering watchers.

You create reactive state with **`ref`** (any value, accessed via `.value` in script) or **`reactive`** (objects). You derive values with **`computed`** (cached, recalculated only when inputs change) and run side effects with **`watch`** (fetch data when a filter changes). Getting these four right covers most of Vue.

**Words you'll meet below**

- **`ref`**: a reactive container for any value; `.value` in script, unwrapped automatically in templates.
- **`reactive`**: a deeply reactive proxy of an object.
- **`computed`**: a cached derived value that tracks its dependencies.
- **`watch` / `watchEffect`**: run side effects when specific sources change / when anything read inside changes.
- **Proxy**: the JavaScript feature Vue uses to intercept reads and writes.
- **`shallowRef`**: reactivity only on `.value` replacement, for large immutable data.
- **`toRefs`**: converts a reactive object's properties to refs so destructuring keeps reactivity.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Fine-grained reactivity (signals) is now everywhere: Vue's refs, Solid's and Angular's signals, Svelte's runes and a TC39 proposal for native signals. It's the observer pattern made automatic by tracking reads.

**In this track.** Reactivity powers [components]({{ site.baseurl }}/web/components/) and [templates]({{ site.baseurl }}/web/templates-directives/); [composables]({{ site.baseurl }}/web/composables/) package reactive logic; [Pinia]({{ site.baseurl }}/web/pinia/) stores are reactive state shared across components.

**Where it shows up.** Every component's state, form models, filters that trigger reloads, and bugs where the UI doesn't update because reactivity was lost.

</details>

## The idea

- **Prefer `ref`** for consistency (works with any type; explicit `.value` in script).
- **`computed` for anything derived** (filtered lists, totals, labels); never store derived data in separate state that you keep in sync by hand.
- **`watch` for side effects** (fetching, saving, syncing to the URL); not for deriving state.
- **Watch sources** precisely: a ref, a getter `() => props.id`, or an array of them; `{ immediate: true }` to run once at start.
- **Don't destructure reactive objects or props** without `toRefs` (Vue 3.5 keeps destructured props reactive in `script setup`, but plain `reactive` objects still lose it).
- **Large immutable data** (big API lists): `shallowRef` avoids deep proxying costs.

## In code

```typescript
import { ref, computed, watch, shallowRef } from 'vue';

const statusFilter = ref<OrderStatus | 'ALL'>('ALL');
const orders = shallowRef<OrderView[]>([]);                  // replaced as a whole on reload

const visible = computed(() =>
  statusFilter.value === 'ALL' ? orders.value : orders.value.filter(o => o.status === statusFilter.value));

const total = computed(() => visible.value.reduce((sum, o) => sum + Number(o.total.amount), 0));

// side effect: reload when the filter changes, cancelling the previous request
watch(statusFilter, async (status, _old, onCleanup) => {
  const ctrl = new AbortController();
  onCleanup(() => ctrl.abort());
  orders.value = await api.orders({ status }, ctrl.signal);
}, { immediate: true });
```

## Pitfalls & production gotchas

- **Forgetting `.value`** in script (comparing the ref object instead of its value).
- **Losing reactivity** by destructuring `reactive` objects or copying a value out of a ref.
- **Using `watch` to keep two pieces of state in sync** instead of `computed`.
- **Mutating arrays inside a `shallowRef`** (`orders.value.push(...)`) without replacing it, so nothing updates.
- **Deep watchers on big objects**, expensive on every change.

## Interview angle

> **`ref` vs `reactive`?** `ref` wraps any value and is accessed via `.value`; `reactive` makes an object deeply reactive but can't hold primitives and loses reactivity when destructured.
>
> **`computed` vs `watch`?** `computed` derives cached values from state; `watch` runs side effects when state changes.
>
> **How does Vue know what to re-render?** It tracks reactive reads during rendering and computed evaluation, and triggers those effects when the values change.

## My notes

<p class="empty">Nothing here yet.</p>
