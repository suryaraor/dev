---
layout: concept
track: web
n: 19
slug: accessibility
title: "Accessibility (a11y)"
gist: "Semantic HTML, keyboard access, labels, focus management and contrast, so everyone can use the app, including people using screen readers."
layers: [client]
permalink: /web/accessibility/
---

<div class="intro" markdown="1">

**New to this? Start here.**

About one in six people has some form of disability, and everyone has temporary or situational limits: a broken arm, bright sunlight, a noisy room. **Accessibility** means building the UI so it works for people who navigate by keyboard, use screen readers, zoom the page, or can't distinguish certain colours.

Most of it comes from doing the basics right: real `button` and `a` elements instead of clickable `div`s, a `label` for every input, headings in order, visible focus, enough colour contrast, and moving focus sensibly when dialogs open or routes change. It's also often a legal requirement (ADA in the US, the European Accessibility Act in the EU).

**Words you'll meet below**

- **WCAG**: Web Content Accessibility Guidelines; level AA is the usual target.
- **Semantic HTML**: elements that describe meaning (`button`, `nav`, `main`, `h1`), which assistive technology understands.
- **ARIA**: attributes that add accessibility information when HTML alone can't.
- **Accessible name**: what a screen reader announces for an element (label text, `aria-label`).
- **Focus management**: controlling where keyboard focus goes after actions.
- **Contrast ratio**: text vs background luminance; 4.5:1 for normal text at AA.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** WCAG 2.2 is the current standard, referenced by laws worldwide. Automated tools (axe, Lighthouse) catch around a third of issues; the rest need keyboard and screen reader testing. The first rule of ARIA is to not use ARIA when a native element does the job.

**In this track.** Accessible markup lives in [components]({{ site.baseurl }}/web/components/) and [templates]({{ site.baseurl }}/web/templates-directives/); [forms]({{ site.baseurl }}/web/forms-validation/) need labels and linked errors; [tests]({{ site.baseurl }}/web/testing-frontend/) that query by role double as accessibility checks; route changes in [Vue Router]({{ site.baseurl }}/web/vue-router/) need focus handling.

**Where it shows up.** Custom dropdowns and modals, icon-only buttons, error messages, colour-coded statuses, procurement requirements for B2B software, and audits.

</details>

## The idea

- **Use native elements**: `button` for actions, `a` for navigation, `input` with `label`, `table` for tabular data.
- **Keyboard:** everything reachable and operable with Tab, Enter, Space and Escape; visible focus styles.
- **Names:** icon-only buttons need `aria-label`; images need `alt` (empty for decorative ones).
- **Status and errors:** link errors to inputs (`aria-describedby`), announce async results with `role="status"` or `aria-live`.
- **Colour:** never the only signal (add text or icons to status colours); meet contrast ratios.
- **Dialogs:** trap focus inside, return focus on close, close on Escape (the native `dialog` element helps).
- **Route changes:** move focus to the new page's main heading and update the document title.
- **Test:** axe in component tests, keyboard-only walkthroughs, and occasionally a screen reader (NVDA, VoiceOver).

## In code

{% raw %}
```html
<!-- not accessible: div button, colour-only status, icon without a name -->
<div class="btn" @click="remove(o.id)"><TrashIcon /></div>
<span class="dot red"></span>

<!-- accessible -->
<button type="button" @click="remove(o.id)" :aria-label="`Remove order ${o.id}`"><TrashIcon aria-hidden="true" /></button>
<span class="status status-cancelled"><XIcon aria-hidden="true" /> Cancelled</span>

<p role="status" aria-live="polite">{{ saveMessage }}</p>
```
{% endraw %}

```typescript
// move focus and update the title after navigation
router.afterEach(to => {
  document.title = `${to.meta.title ?? 'Shop'} · Acme`;
  requestAnimationFrame(() => document.querySelector<HTMLElement>('main h1')?.focus());   // h1 has tabindex="-1"
});

// automated checks in component tests
import { axe } from 'vitest-axe';
test('order form has no obvious a11y violations', async () => {
  const { container } = render(OrderForm);
  expect(await axe(container)).toHaveNoViolations();
});
```

## Pitfalls & production gotchas

- **Clickable `div`s and `span`s** that keyboards and screen readers can't use.
- **Removing focus outlines** for aesthetics with no replacement.
- **Custom selects and date pickers** built from scratch without keyboard support; use accessible component libraries.
- **Placeholder text as labels**.
- **Relying only on automated tools**.

## Interview angle

> **What are the most common accessibility problems in SPAs?** Non-semantic interactive elements, missing labels and names, poor focus management on dialogs and route changes, and low contrast or colour-only information.
>
> **When should you use ARIA?** Only when native HTML can't express the semantics; native elements come with keyboard behaviour and roles built in.
>
> **How do you test accessibility?** Automated checks (axe, Lighthouse) plus manual keyboard testing and screen reader spot checks.

## My notes

<p class="empty">Nothing here yet.</p>
