---
layout: concept
track: web
n: 9
slug: templates-directives
title: "Templates & Directives: v-if, v-for, v-model and Keys"
gist: "Conditionals, lists, bindings, events and two-way form bindings in templates, and why list keys matter."
layers: [client]
permalink: /web/templates-directives/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Vue templates are HTML extended with **directives**, attributes starting with `v-` that add behaviour. `v-if` renders an element only when a condition is true. `v-for` repeats it for each item in a list. `v-bind` (shortened to `:`) binds attributes to state. `v-on` (shortened to `@`) listens for events. `v-model` creates a two-way binding with form inputs.

Templates look simple, but two details cause many bugs: list **keys** (how Vue tracks which item is which when a list changes), and the difference between `v-if` and `v-show`. Templates are also where Vue's XSS protection lives: text is escaped automatically, unless you deliberately bypass it.

**Words you'll meet below**

- **Directive**: a special attribute like `v-if`, `v-for`, `v-model`.
- **`v-if` / `v-else-if` / `v-else`**: conditional rendering (elements created or destroyed).
- **`v-show`**: toggles CSS display (element stays in the DOM).
- **`v-for` with `:key`**: list rendering with stable identities.
- **`:attr` / `@event`**: shorthand for `v-bind` and `v-on`.
- **Event modifiers**: `.prevent`, `.stop`, `.enter` and others.
- **`v-html`**: inserts raw HTML, bypassing escaping.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Vue's templates compile to optimised render functions at build time, with static parts hoisted so updates touch only dynamic nodes. Thymeleaf users will find the attribute-directive style familiar.

**In this track.** Directives render [reactive]({{ site.baseurl }}/web/reactivity/) state from [components]({{ site.baseurl }}/web/components/); `v-model` drives [forms]({{ site.baseurl }}/web/forms-validation/); `v-html` is the XSS risk covered in [XSS]({{ site.baseurl }}/sec/xss/).

**Where it shows up.** Every template: tables of orders, conditional error messages, forms, and the "wrong row got deleted" bug from index keys.

</details>

## The idea

- **Keys:** use a stable unique id (`:key="o.id"`), never the array index for lists that change; index keys make Vue reuse the wrong DOM and component state.
- **`v-if` vs `v-show`**: `v-if` for conditions that rarely change or expensive subtrees; `v-show` for frequent toggles.
- **Don't combine `v-if` and `v-for`** on one element; filter with a `computed` instead.
- **Event modifiers** replace boilerplate (`@submit.prevent`).
- **`v-model` modifiers**: `.trim`, `.number`, `.lazy`.
- **Avoid `v-html`** with untrusted data; sanitise if unavoidable.

## In code

{% raw %}
```html
<script setup lang="ts">
import { ref, computed } from 'vue';
const query = ref('');
const showClosed = ref(false);
const visible = computed(() => orders.value
  .filter(o => showClosed.value || o.status !== 'CANCELLED')
  .filter(o => o.id.includes(query.value.trim())));
</script>

<template>
  <form @submit.prevent="reload">
    <input v-model.trim="query" placeholder="Search by order id" />
    <label><input type="checkbox" v-model="showClosed" /> Show cancelled</label>
  </form>

  <p v-if="loading">Loading...</p>
  <p v-else-if="error" role="alert">{{ error.title }}</p>
  <table v-else-if="visible.length">
    <tr v-for="o in visible" :key="o.id" :class="{ cancelled: o.status === 'CANCELLED' }">
      <td>{{ o.id }}</td>
      <td>{{ formatMoney(o.total) }}</td>
      <td><button @click="select(o.id)" :disabled="o.status !== 'OPEN'">Edit</button></td>
    </tr>
  </table>
  <p v-else>No orders found.</p>

  <aside v-show="panelOpen">...</aside>
</template>
```
{% endraw %}

## Pitfalls & production gotchas

- **Index as key** in editable or sortable lists, causing input values to jump between rows.
- **`v-if` with `v-for`** on the same element (in Vue 3 `v-if` runs first and can't see the loop variable).
- **Heavy expressions in templates** re-evaluated every render; move them to `computed`.
- **`v-html` with user content**: stored XSS.
- **Forgetting `.prevent`** on form submit, reloading the page.

## Interview angle

> **Why does `v-for` need a key?** So Vue can track each item's identity across updates and reuse or move the right DOM nodes and component state.
>
> **`v-if` vs `v-show`?** `v-if` adds or removes the element; `v-show` toggles its visibility with CSS. Use `v-show` for frequent toggles.
>
> **Is Vue template output safe from XSS?** Text interpolation and bindings are escaped; `v-html` and building URLs from input can still introduce XSS.

## My notes

<p class="empty">Nothing here yet.</p>
