---
layout: concept
track: web
n: 13
slug: forms-validation
title: "Forms & Validation"
gist: "v-model-bound form state, client-side validation for fast feedback, server-side validation as the authority, and field errors mapped from Problem Details."
layers: [client, controller]
permalink: /web/forms-validation/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Forms are where users and your API meet most directly: sign-up, checkout, address changes. Good forms give **immediate feedback** ("this email looks wrong") without waiting for a round trip, handle **server errors** gracefully ("that email is already registered"), disable double submissions, and stay accessible.

The rule that matters most: **client-side validation is for user experience; server-side validation is for correctness and security**. Anyone can bypass the browser. So the Spring backend validates everything, returns field errors in a standard shape, and the Vue form displays them next to the right fields.

**Words you'll meet below**

- **Form model**: the reactive object bound to inputs with `v-model`.
- **Client-side validation**: checks in the browser for fast feedback.
- **Schema validation**: rules declared once (Zod, Valibot, Yup) and reused.
- **Touched / dirty**: a field the user has visited / changed.
- **Field errors from the server**: validation failures mapped back to inputs.
- **VeeValidate / FormKit**: Vue form libraries.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** HTML has built-in validation (`required`, `type="email"`, `pattern`), and schema libraries let you share rules between frontend and Node backends. With a Java backend, the authoritative rules live in Bean Validation; the frontend mirrors the most useful ones for UX.

**In this track.** Forms use [`v-model`]({{ site.baseurl }}/web/templates-directives/) and [components]({{ site.baseurl }}/web/components/); errors come from [API calls]({{ site.baseurl }}/web/api-calls/) in the [Problem Details]({{ site.baseurl }}/api/error-contracts/) format, produced by Spring [validation]({{ site.baseurl }}/boot/validation/).

**Where it shows up.** Registration, checkout and address forms, admin edit screens, and support tickets about forms that "don't say what's wrong".

</details>

## The idea

- **Show errors after a field is touched** or on submit, not while the user is still typing the first character.
- **Validate on the server always**; mirror key rules on the client.
- **Map Problem Details field errors** (`pointer` or field name) onto the form's error state.
- **Disable the submit button while submitting**, and send an idempotency key for important operations.
- **Keep the form model separate** from the server entity; submit a DTO.
- **Accessibility:** labels for every input, errors linked with `aria-describedby`, focus the first invalid field.

## In code

{% raw %}
```html
<script setup lang="ts">
import { reactive, ref } from 'vue';
import { z } from 'zod';

const schema = z.object({
  email: z.string().email('Enter a valid email'),
  fullName: z.string().min(2, 'Enter your name'),
  zip: z.string().regex(/^\d{5}$/, 'Enter a 5-digit ZIP code'),
});
type Form = z.infer<typeof schema>;

const form = reactive<Form>({ email: '', fullName: '', zip: '' });
const errors = ref<Partial<Record<keyof Form, string>>>({});
const submitting = ref(false);

async function submit() {
  const parsed = schema.safeParse(form);
  errors.value = parsed.success ? {} : Object.fromEntries(parsed.error.issues.map(i => [i.path[0], i.message]));
  if (!parsed.success) return;
  submitting.value = true;
  try {
    await api.register(parsed.data);
  } catch (p) {
    if (isProblem(p) && p.status === 400 && Array.isArray((p as any).errors))
      for (const e of (p as any).errors) errors.value[e.pointer.replace(/^\//, '') as keyof Form] = e.message;   // server is the authority
    else throw p;
  } finally { submitting.value = false; }
}
</script>

<template>
  <form @submit.prevent="submit" novalidate>
    <label for="email">Email</label>
    <input id="email" v-model.trim="form.email" type="email" autocomplete="email"
           :aria-invalid="!!errors.email" aria-describedby="email-err" />
    <p id="email-err" class="error" v-if="errors.email">{{ errors.email }}</p>
    <!-- fullName and zip fields follow the same pattern -->
    <button type="submit" :disabled="submitting">{{ submitting ? 'Saving...' : 'Create account' }}</button>
  </form>
</template>
```
{% endraw %}

## Pitfalls & production gotchas

- **Client-only validation**, trivially bypassed.
- **Rules drifting** between frontend and backend; keep the backend authoritative and test error mapping.
- **Double submissions** from repeated clicks.
- **Generic "something went wrong"** instead of showing the server's field errors.
- **Placeholders instead of labels**, hurting accessibility and usability.

## Interview angle

> **Where should validation happen?** On the server always (authoritative, secure), and on the client for fast feedback.
>
> **How do you show server-side validation errors in a form?** Return field-level errors in a standard format (Problem Details) and map them onto the corresponding inputs.
>
> **How do you prevent double submission?** Disable the submit button while the request is in flight, and use idempotency keys for critical operations.

## My notes

<p class="empty">Nothing here yet.</p>
