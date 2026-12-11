---
layout: concept
track: web
n: 8
slug: components
title: "Components: Props, Events, v-model & Slots"
gist: "Data flows down as props, changes flow up as events, v-model connects the two, and slots let parents pass in markup."
layers: [client]
permalink: /web/components/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Components need to communicate. Vue's rule is **one-way data flow**: a parent passes data down to a child through **props**; the child never changes props directly but **emits events** to tell the parent something happened ("cancel clicked", "value changed"). The parent decides what to do.

Two features build on this. **`v-model`** on a component is shorthand for "pass a value down and listen for its update event", perfect for form inputs. **Slots** let a parent pass markup into a child, so a `Card` or `Modal` component can wrap whatever content it's given. With these, you can build a library of reusable pieces with clear contracts.

**Words you'll meet below**

- **Props**: inputs to a component, declared with `defineProps`.
- **Emits**: events a component can fire, declared with `defineEmits`.
- **One-way data flow**: parent owns the data; children request changes via events.
- **`defineModel`**: declares a two-way bound prop for `v-model` (Vue 3.4+).
- **Slots**: placeholders for parent-provided content; named and scoped slots.
- **Provide / inject**: passing values down many levels without props.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Props down, events up" is the common model in React, Vue, Svelte and Angular; it keeps state changes traceable. Component libraries (Vuetify, PrimeVue, Element Plus, shadcn-vue) are built entirely on these contracts.

**In this track.** Components render with [templates and directives]({{ site.baseurl }}/web/templates-directives/) and use [reactivity]({{ site.baseurl }}/web/reactivity/); shared non-visual logic goes into [composables]({{ site.baseurl }}/web/composables/) and app-wide state into [Pinia]({{ site.baseurl }}/web/pinia/). [Forms]({{ site.baseurl }}/web/forms-validation/) rely heavily on `v-model`.

**Where it shows up.** Reusable inputs, tables, dialogs and layout components; prop drilling problems in deep trees; and design-system libraries.

</details>

## The idea

- **Type props and emits** with TypeScript generics on `defineProps` and `defineEmits`.
- **Never mutate props**; emit an event or use `defineModel` for two-way bindings.
- **Keep components focused**: presentational components get data via props; container components load data and pass it down.
- **Slots for flexible layout** instead of many boolean props (`showHeader`, `showFooter`...).
- **Provide/inject** for deep, app-level context (theme, current user); props for everything else.
- **Keys and identity**: give list items stable `:key`s (next page).

## In code

{% raw %}
```html
<!-- MoneyInput.vue: v-model support with defineModel -->
<script setup lang="ts">
const amount = defineModel<string>({ required: true });
defineProps<{ currency: string; label: string }>();
</script>
<template>
  <label>{{ label }}
    <input v-model="amount" inputmode="decimal" pattern="^\d+(\.\d{1,2})?$" />
    <span>{{ currency }}</span>
  </label>
</template>
```

```html
<!-- BaseCard.vue: slots -->
<template>
  <section class="card">
    <header><slot name="title" /></header>
    <slot />                                         <!-- default slot -->
    <footer v-if="$slots.actions"><slot name="actions" /></footer>
  </section>
</template>
```

```html
<!-- parent -->
<script setup lang="ts">
import { ref } from 'vue';
const refund = ref('0.00');
function onCancel(id: string) { orders.cancel(id); }
</script>
<template>
  <BaseCard>
    <template #title>Refund</template>
    <MoneyInput v-model="refund" currency="USD" label="Amount" />
    <template #actions><button @click="submitRefund">Refund</button></template>
  </BaseCard>
  <OrderCard v-for="o in orders.list" :key="o.id" :order="o" @cancel="onCancel" />
</template>
```
{% endraw %}

## Pitfalls & production gotchas

- **Mutating props** (Vue warns), especially objects passed down and edited in place.
- **Prop drilling** through five levels; use provide/inject or a store.
- **Boolean-prop explosions** instead of slots.
- **Untyped events** whose payloads drift from what parents expect.
- **Components that fetch their own data everywhere**, causing duplicate requests; lift loading to a container or store.

## Interview angle

> **How do Vue components communicate?** Parents pass props down; children emit events up; shared state goes in a store; deep context via provide/inject.
>
> **How does `v-model` work on a custom component?** It binds a `modelValue` prop and listens for `update:modelValue`; `defineModel` declares both.
>
> **What are slots for?** Letting the parent supply markup inside a child component, for flexible, composable layouts.

## My notes

<p class="empty">Nothing here yet.</p>
