---
layout: concept
track: web
n: 10
slug: composables
title: "Composables: Reusable Stateful Logic"
gist: "Plain functions that use Vue's reactivity and lifecycle to package logic like data fetching, debouncing or local storage, shared across components."
layers: [client]
permalink: /web/composables/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Components share markup through child components. To share *logic* (fetching data with loading and error states, debouncing a search box, syncing a value to local storage, tracking window size), Vue uses **composables**: ordinary functions, named `useSomething`, that create reactive state and return it.

A composable is like a small service with state, but scoped to the component that calls it: each call gets its own state, and lifecycle hooks inside it attach to that component. They replace mixins from Vue 2 with something explicit, typed and easy to test.

**Words you'll meet below**

- **Composable**: a function using the Composition API to encapsulate reactive logic, named `useX`.
- **Lifecycle hooks**: `onMounted`, `onUnmounted` and friends, usable inside composables.
- **`MaybeRefOrGetter`**: accepting a ref, a getter or a plain value as input.
- **`toValue`**: unwrapping such an input.
- **VueUse**: a large library of ready-made composables.
- **Effect scope**: the context that cleans up watchers when a component unmounts.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Composables are Vue's version of React hooks, with fewer rules because Vue's reactivity tracks dependencies itself. VueUse covers hundreds of common needs (`useDebounceFn`, `useLocalStorage`, `useIntersectionObserver`), so check it before writing your own.

**In this track.** Composables package [reactivity]({{ site.baseurl }}/web/reactivity/), wrap [API calls]({{ site.baseurl }}/web/api-calls/) and [async]({{ site.baseurl }}/web/event-loop/) state, and complement [Pinia]({{ site.baseurl }}/web/pinia/) (composables for per-component state, stores for shared state).

**Where it shows up.** `useOrders`, `useCurrentUser`, `usePagination`, `useDebouncedSearch` in a typical Vue codebase.

</details>

## The idea

- **Name them `useX`** and call them at the top of `script setup` (synchronously, so lifecycle hooks attach correctly).
- **Accept refs or getters as inputs** (`MaybeRefOrGetter`) and react to changes with `watch` and `toValue`.
- **Return refs** (not a reactive object) so callers can destructure.
- **Clean up** listeners and timers with `onUnmounted` or watcher cleanup.
- **Per-call state** is the default; for state shared across components, use a store.
- **Test them** like functions (call, change inputs, assert outputs), mounting a tiny host component when lifecycle hooks are involved.

## In code

```typescript
// useFetch.ts: data, error and loading for any GET endpoint, re-fetching when the URL changes
import { ref, shallowRef, watch, toValue, type MaybeRefOrGetter } from 'vue';

export function useFetch<T>(url: MaybeRefOrGetter<string | null>) {
  const data = shallowRef<T | null>(null);
  const error = ref<ProblemDetail | null>(null);
  const loading = ref(false);

  watch(() => toValue(url), async (u, _old, onCleanup) => {
    if (!u) return;
    const ctrl = new AbortController();
    onCleanup(() => ctrl.abort());
    loading.value = true; error.value = null;
    try {
      const res = await fetch(u, { signal: ctrl.signal, credentials: 'include' });
      if (!res.ok) { error.value = await res.json(); return; }
      data.value = await res.json() as T;
    } catch (e) {
      if (!(e instanceof DOMException && e.name === 'AbortError')) error.value = { type: 'about:blank', title: 'Network error', status: 0 };
    } finally { loading.value = false; }
  }, { immediate: true });

  return { data, error, loading };
}
```

```typescript
// in a component
const props = defineProps<{ customerId: string }>();
const { data: orders, loading, error } = useFetch<OrderView[]>(() => `/api/customers/${props.customerId}/orders`);
```

## Pitfalls & production gotchas

- **Calling composables conditionally or after `await`** in `setup`, so hooks attach to nothing.
- **Returning a `reactive` object** that loses reactivity when the caller destructures it.
- **Module-level state by accident** (refs declared outside the function), shared by every caller.
- **Leaking listeners** (`window.addEventListener` without removal).
- **Reinventing VueUse**.

## Interview angle

> **What is a composable?** A function using Vue's Composition API to encapsulate and reuse stateful logic, returning reactive state and functions.
>
> **Composable vs Pinia store?** Composables give each caller its own state by default; stores hold shared, app-wide state.
>
> **Why return refs rather than a reactive object?** Refs stay reactive when the caller destructures them.

## My notes

<p class="empty">Nothing here yet.</p>
