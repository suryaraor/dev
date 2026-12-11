---
layout: concept
track: claude
n: 22
slug: keeping-up
title: "Keeping Up with a Field That Changes Monthly"
gist: "New models, new API fields and new tools arrive every few months; a migration habit, pinned behaviour and evals keep you shipping instead of chasing."
layers: [service]
permalink: /claude/keeping-up/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Most of the Java stack changes slowly: a Spring Boot minor release every six months, a Java LTS every two years. The Claude platform changes every few months. Models are released and retired, request fields are added and removed, defaults change, and features move from beta to general availability. A tutorial from last year can contain code that now returns a 400.

This is manageable with a few habits: put models and settings in configuration, keep an eval set that tells you whether a change helped, read the migration guide for each release, and change one thing at a time. The pages in this track describe the platform as of their writing; the habits on this page are what keep your code correct after that.

**Words you'll meet below**

**Words you'll meet below**

- **Migration guide**: the per-model notes on breaking changes and new defaults.
- **Deprecation schedule**: published retirement dates for old model IDs.
- **API version header**: `anthropic-version`, pinned per client, moved deliberately.
- **Beta header**: opt-in flag for features that may still change.
- **Prompt cruft**: instructions written for old models that now hurt newer ones.
- **Regression eval**: a fixed test set run before and after every change.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Teams that treat the model as a fixed dependency get surprised twice a year. Teams that treat it like a fast-moving library, with pinned versions, changelogs, tests and scheduled upgrades, keep shipping.

**In this track.** Choosing models is ({{ site.baseurl }}/claude/claude-models/); the eval habit is ({{ site.baseurl }}/agentic/agent-evals/); cost re-tuning after an upgrade is ({{ site.baseurl }}/agentic/agent-cost/).

**Where it shows up.** Every production LLM feature older than six months.

</details>

## The idea

- **One place for model IDs and settings** per route, in configuration.
- **Upgrade on a schedule**, not when a retirement email arrives.
- **Read the migration notes first**: removed fields, new defaults (effort, thinking), changed tool behaviour.
- **Run the eval before and after**; change one variable at a time (model, then effort, then prompt).
- **Audit prompts on upgrade**: shouting in capitals, step-by-step micromanagement and workarounds for old weaknesses often hurt newer models.
- **Beta features are opt-in and may change**; isolate them behind your own interface.
- **Keep the SDK current**; new fields arrive in SDK releases first.

## In code

```java
// a smoke test per route, run in CI on every model or prompt change
@ParameterizedTest
@MethodSource("goldenTickets")
void triageMatchesGoldenLabels(GoldenTicket g) {
    var result = triage.classify(g.body());
    assertThat(result.category()).isEqualTo(g.expectedCategory());
}

@Test
void triageAccuracyHoldsOnFullSet() {
    double accuracy = evalRunner.run("ticket-triage", goldenSet());
    assertThat(accuracy).isGreaterThanOrEqualTo(0.92);     // the bar the current model meets
}
```

## Pitfalls & production gotchas

- **Copying code from old blog posts** that uses removed parameters.
- **Upgrading model, prompt and effort at once**, so nobody knows what helped or hurt.
- **No eval**, so upgrades are decided by a few demo prompts.
- **Beta features spread through the codebase** without an abstraction.
- **Retirement dates noticed only when requests start failing.**

## Interview angle

> **How do you manage frequent model releases?** Configuration per route, a regression eval, reading migration notes and changing one variable at a time.
>
> **What is prompt cruft?** Instructions written to work around older models that are unnecessary or harmful for newer ones.
>
> **Why isolate beta features?** They may change shape or behaviour; an internal interface limits the blast radius.

## My notes

<p class="empty">Nothing here yet.</p>
