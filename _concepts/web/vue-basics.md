---
layout: concept
track: web
n: 6
slug: vue-basics
title: "Vue 3 Essentials: Single-File Components"
gist: "A component is a .vue file with a template, a script setup block and scoped styles; Vue re-renders it whenever the reactive state it uses changes."
layers: [client]
permalink: /web/vue-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Vue** builds user interfaces from **components**: self-contained pieces like `OrderList`, `OrderRow` or `MoneyInput`. Each is usually a **single-file component** (`.vue` file) with three parts: a `<template>` describing the HTML, a `<script setup lang="ts">` block with state and logic, and an optional `<style scoped>` block.

The core idea is **declarative rendering**: you don't manipulate the DOM by hand. You describe what the UI should look like for the current state, and when the state changes, Vue updates exactly the parts of the page that depend on it. For a backend developer, it's like a server-side template that re-renders itself, efficiently, whenever its model changes.

**Words you'll meet below**

- **Component**: a reusable UI building block with its own template, state and logic.
- **Single-file component (SFC)**: a `.vue` file combining template, script and style.
- **`script setup`**: the concise Composition API syntax; top-level bindings are available in the template.
- **Template**: HTML with Vue syntax for interpolation, bindings and directives.
- **Reactive state**: data Vue tracks so it can re-render when it changes.
- **Virtual DOM**: an in-memory representation Vue diffs to apply minimal DOM updates.
- **Scoped styles**: CSS that applies only to this component.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Vue (Evan You, 2014) sits alongside React and Angular as a major frontend framework; Vue 3 (2020) introduced the Composition API and TypeScript-first design. Nuxt is Vue's full-stack framework. The component model and reactivity are shared ideas across all modern frameworks, with different syntax.

**In this track.** The next pages cover [reactivity]({{ site.baseurl }}/web/reactivity/), [components, props and events]({{ site.baseurl }}/web/components/), [template directives]({{ site.baseurl }}/web/templates-directives/) and [composables]({{ site.baseurl }}/web/composables/), then the app-level pieces: [routing]({{ site.baseurl }}/web/vue-router/), [state]({{ site.baseurl }}/web/pinia/) and [API calls]({{ site.baseurl }}/web/api-calls/). Tooling is [Vite]({{ site.baseurl }}/web/vite/).

**Where it shows up.** Every screen of the Vue frontend that calls your Spring APIs, from login to order history.

</details>

## The idea

- **One component per file**, PascalCase names (`OrderList.vue`).
- **`script setup` + TypeScript** is the recommended style; everything declared at the top level is usable in the template.
- **Templates are declarative**: interpolate values with double curly braces, bind attributes with `:attr`, handle events with `@event`.
- **Composition over inheritance**: build screens from small components and share logic with composables.
- **Scoped styles** by default; global styles only for the design system.

## In code

{% raw %}
```html
<!-- OrderCard.vue -->
<script setup lang="ts">
import { computed } from 'vue';
import type { OrderView } from '@/api/types';
import { formatMoney } from '@/lib/money';

const props = defineProps<{ order: OrderView }>();
const emit = defineEmits<{ cancel: [id: string] }>();

const canCancel = computed(() => props.order.status === 'OPEN');
</script>

<template>
  <article class="card">
    <h3>Order {{ order.id }}</h3>
    <p>{{ formatMoney(order.total) }} · <span :class="['status', order.status.toLowerCase()]">{{ order.status }}</span></p>
    <button v-if="canCancel" type="button" @click="emit('cancel', order.id)">Cancel</button>
  </article>
</template>

<style scoped>
.card { border: 1px solid #ddd; border-radius: 8px; padding: 1rem; }
.status.paid { color: #0e7c66; }
</style>
```
{% endraw %}

```typescript
// main.ts: create and mount the app
import { createApp } from 'vue';
import { createPinia } from 'pinia';
import App from './App.vue';
import { router } from './router';

createApp(App).use(createPinia()).use(router).mount('#app');
```

## Pitfalls & production gotchas

- **Manipulating the DOM directly** (`document.querySelector`) instead of changing state.
- **Giant components** mixing data loading, business rules and presentation; split them.
- **Options API and Composition API mixed** inconsistently across a codebase; pick one (Composition with `script setup` for new code).
- **Logic in templates**: long expressions belong in `computed` values.

## Interview angle

> **What is a single-file component?** A `.vue` file containing a component's template, script and scoped styles.
>
> **What does declarative rendering mean?** You describe the UI for the current state; the framework updates the DOM when state changes.
>
> **Why `script setup`?** Less boilerplate, better TypeScript inference, and top-level bindings automatically exposed to the template.

## My notes

<p class="empty">Nothing here yet.</p>
