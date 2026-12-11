---
layout: concept
track: agentic
n: 21
slug: agent-cost
title: "Cost & Latency Engineering for Agents"
gist: "Agent bills are dominated by repeated input; cache the prefix, trim the context, right-size effort and models per step, batch what can wait, and measure cost per completed task."
layers: [service]
permalink: /agentic/agent-cost/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A chat request costs fractions of a cent. An agent run with forty turns, each resending a growing history of tool results, can cost dollars, and latency adds up the same way. Agent cost is mostly **input tokens resent every turn**, so the biggest wins come from what is resent and how it is priced, not from shaving the output.

The levers, roughly in order: **prompt caching** of the stable prefix; **context hygiene** (clear stale tool results, compact results, isolate reading in sub-agents); **effort** tuned per step; **model choice** per step (a small model for reading and routing); **batch** pricing for work nobody waits on; and **fewer turns** through better tools and programmatic tool calling. Measure **cost per completed task**, because a cheap run that fails is the most expensive kind.

**Words you'll meet below**

**Words you'll meet below**

- **Cost per completed task**: total spend divided by successful outcomes.
- **Input-dominated cost**: agent spend driven by resent context rather than output.
- **Cache hit rate**: the share of input tokens served from the prompt cache.
- **Model cascade**: cheap model first, escalate to a stronger one when needed.
- **Fast mode / priority**: paying more for lower latency where it matters.
- **Turn count**: the number of model calls per run; each one resends the context.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Teams often try to cut cost by switching to the smallest model, and lose quality. The bigger savings usually come from caching and context design, which cost nothing in quality, followed by effort tuning on the same model.

**In this track.** The mechanics are ({{ site.baseurl }}/claude/prompt-caching/), ({{ site.baseurl }}/claude/batches/), ({{ site.baseurl }}/claude/thinking-effort/) and ({{ site.baseurl }}/claude/tool-search/); context design is ({{ site.baseurl }}/agentic/context-engineering/); measuring quality while cutting cost is ({{ site.baseurl }}/agentic/agent-evals/).

**Where it shows up.** Every agent that moves from pilot to production traffic, and every monthly cloud bill review.

</details>

## The idea

- **Free wins first**: cache the stable prefix, remove silent cache invalidators, trim tool results.
- **Then trade-offs**: lower effort per step, smaller models for read-heavy sub-agents, batch for offline work.
- **Fewer turns**: task-shaped tools and code-composed tool calls beat long chains of tiny calls.
- **Measure per task**: success rate, cost and latency together, per route and per tenant.
- **Change one lever at a time** and check the eval after each.
- **Latency**: stream, parallelise independent tool calls, cache, and use faster modes only on interactive paths.

## In code

```java
record RunCost(long inputTokens, long cacheReadTokens, long cacheWriteTokens, long outputTokens) {
    double usd(Price p) {
        return (inputTokens * p.input() + cacheReadTokens * p.cacheRead()
              + cacheWriteTokens * p.cacheWrite() + outputTokens * p.output()) / 1_000_000.0;
    }
    double cacheHitRate() {
        long totalIn = inputTokens + cacheReadTokens + cacheWriteTokens;
        return totalIn == 0 ? 0 : (double) cacheReadTokens / totalIn;
    }
}
// weekly report per route: success rate, cost per completed task, p50/p95 latency, cache hit rate
```

## Pitfalls & production gotchas

- **Switching to a smaller model first** and losing quality, before trying caching and effort.
- **Cache hit rate near zero** because of a timestamp in the prompt.
- **Measuring cost per request** instead of per completed task.
- **Unbounded runs** with no budget, especially on scheduled jobs.
- **Several changes at once**, so nobody knows which one cut cost or broke quality.

## Interview angle

> **What dominates the cost of an agent run?** Input tokens resent on every turn as the context grows.
>
> **In what order would you reduce agent cost?** Caching and context hygiene first, then effort per step, then smaller models for sub-tasks, batch for offline work, and fewer turns through better tools.
>
> **Why measure cost per completed task?** A cheaper run that fails or needs retries is more expensive than a slightly dearer one that succeeds.

## My notes

<p class="empty">Nothing here yet.</p>
