---
layout: concept
track: claude
n: 3
slug: thinking-effort
title: "Adaptive Thinking & the Effort Dial"
gist: "Current Claude models decide how much to reason per request; you steer depth and spend with effort, from low to max."
layers: [service]
permalink: /claude/thinking-effort/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Before answering a hard question, Claude can **think**: produce internal reasoning, then the answer. On current models this is **adaptive**: the model decides when and how much to think, including between tool calls, and on the newest models thinking cannot be switched off at all. You no longer set a token budget for thinking.

What you control is **effort**: `low`, `medium`, `high`, `xhigh` or `max`. Lower effort means fewer tokens, fewer and more consolidated tool calls and terser replies; higher effort means more thorough work at higher cost and latency. Effort is the first dial to turn when a route is too slow or too expensive, before switching to a smaller model.

**Words you'll meet below**

**Words you'll meet below**

- **Adaptive thinking**: the model chooses how much to reason, request by request.
- **Effort**: `output_config.effort`, the depth-versus-spend dial.
- **Interleaved thinking**: reasoning between tool calls, not only before the first answer.
- **Thinking block**: the content block that carries reasoning, usually returned empty or as a summary.
- **Summarized display**: an opt-in readable summary of the reasoning.
- **Budget tokens**: the old fixed thinking budget, rejected by current models.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Extended thinking" started as an opt-in with a fixed token budget. It became adaptive because a fixed budget was either wasted on easy questions or too small for hard ones. Effort replaced the budget as the knob that developers actually tune.

**In this track.** Effort is one of the main levers in ({{ site.baseurl }}/agentic/agent-cost/) and in model choice ({{ site.baseurl }}/claude/claude-models/). Long agent runs pair it with ({{ site.baseurl }}/agentic/long-running-agents/).

**Where it shows up.** Coding agents run at `high` or `xhigh`; chat and classification usually do well at `low`; a nightly report that must be right may justify `max`.

</details>

## The idea

- **Leave thinking adaptive** and tune effort; on the newest models a disabled-thinking setting or a budget returns a 400.
- **Set effort explicitly per route.** Defaults differ by model (some default to `medium`, others to `high`), so an upgrade can silently change behaviour.
- **Coding and long agent work respond strongly to effort; chat and classification often do not.** Measure per route.
- **Judge cost per completed task, not per request**: a cheaper call that needs extra turns is not cheaper.
- **Pass thinking blocks back unchanged** in multi-turn tool loops; the API needs them to continue reasoning, and drops what the current model cannot read.
- **Ask for a summarized display** only if you show reasoning to users; by default the thinking text is empty and the stream looks like a pause.

## In code

```java
MessageCreateParams params = MessageCreateParams.builder()
    .model("claude-opus-5-5")
    .maxTokens(32000L)
    .thinking(ThinkingConfigAdaptive.builder()
        .display(ThinkingConfigAdaptive.Display.SUMMARIZED)   // optional: readable summary
        .build())
    .outputConfig(OutputConfig.builder()
        .effort(OutputConfig.Effort.HIGH)                      // LOW, MEDIUM, HIGH, XHIGH, MAX
        .build())
    .addUserMessage("Find the race condition in this cache-refresh code: ...")
    .build();

for (ContentBlock block : client.messages().create(params).content()) {
    block.thinking().ifPresent(t -> log.debug("reasoning summary: {}", t.thinking()));
    block.text().ifPresent(t -> System.out.println(t.text()));
}
```

## Pitfalls & production gotchas

- **Copying `budget_tokens` from an old tutorial**; current models reject it.
- **Relying on the default effort**, which differs between models and changes on upgrade.
- **Running every route at `max`** and paying for depth that chat answers do not need.
- **Stripping or editing thinking blocks** in a tool loop, which breaks continuation on models that check history.
- **Treating effort as a length control**; ask for length in the prompt instead.

## Interview angle

> **What replaced fixed thinking budgets?** Adaptive thinking, where the model decides how much to reason, steered by an effort level.
>
> **A route is too expensive. What do you try first?** Lower effort on the same model and measure on the eval, before switching to a smaller model.
>
> **Why keep thinking blocks in a tool-use conversation?** The model continues its reasoning across tool calls; removing or editing them breaks that and can be rejected.

## My notes

<p class="empty">Nothing here yet.</p>
