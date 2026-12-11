---
layout: concept
track: agentic
n: 10
slug: multi-agent
title: "Multi-Agent Systems: When They Help, When They Hurt"
gist: "Several agents can explore more in parallel and keep contexts clean, but they multiply cost and coordination failures; reach for them deliberately."
layers: [service]
permalink: /agentic/multi-agent/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **multi-agent system** uses several agents, each with its own instructions, tools and context, working on parts of a larger job: a lead and researchers, a planner and implementers, a writer and a reviewer. Done well, it explores more ground in parallel and keeps each context focused.

It also has real costs. Token use can be several times higher than a single agent. Agents misunderstand each other's outputs, duplicate work or make conflicting decisions, and failures are harder to trace. Tightly coupled tasks, such as most coding work on one module, often go better with a single capable agent that delegates only read-heavy side tasks.

**Words you'll meet below**

**Words you'll meet below**

- **Multi-agent system**: several agents with separate contexts cooperating on one job.
- **Coordination**: how agents divide work, share results and resolve conflicts.
- **Shared artifact**: a file, document or board that agents read and write instead of chatting.
- **Token multiplier**: how much more a multi-agent run costs than a single agent.
- **Tightly coupled task**: one where each decision depends on the others.
- **Breadth-first task**: one with many independent directions to explore.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Multi-agent designs became popular partly by analogy with human teams. In practice they shine where human teams also split work cleanly (research across sources, parallel reviews) and struggle where one person holding everything in their head works better.

**In this track.** The basic delegation pattern is ({{ site.baseurl }}/agentic/orchestrator-workers/); running several coding agents side by side is ({{ site.baseurl }}/agentic/parallel-agents/); tracing many agents is ({{ site.baseurl }}/agentic/agent-observability/).

**Where it shows up.** Deep research, large audits, parallel code reviews and simulation or debate setups.

</details>

## The idea

- **Good fits**: breadth-first tasks, heavy parallel reading, independent reviews of one artefact, tasks too big for one context.
- **Poor fits**: tightly coupled changes where every step depends on the last, and small tasks.
- **Coordinate through artefacts**, such as files, plans and issue lists, rather than free-form agent chat.
- **One owner for each decision**: the lead decides; workers report.
- **Budget the whole run**, not each agent; set limits on agent count and depth.
- **Measure against a single-agent baseline** on the same tasks before keeping the complexity.

## In code

```text
Lead agent (Opus, high effort)
 ├─ writes plan.md: 5 questions, owner per question, output format
 ├─ spawns 5 research workers (Sonnet or Haiku, read-only tools, 15 turns max each)
 │    each writes findings/<n>.md: claims + sources + confidence
 ├─ reads findings/*.md (summaries only), resolves conflicts, asks one follow-up if needed
 └─ writes report.md; a reviewer agent checks every claim has a source

Budget: 400k tokens total, 20 minutes wall clock, max 6 agents, no nested spawning.
```

## Pitfalls & production gotchas

- **Several agents for a task one agent handles**, at several times the cost.
- **Agents editing the same files** in parallel and overwriting each other.
- **Chatty coordination** that burns tokens on agents talking to agents.
- **No single decision owner**, producing inconsistent results.
- **No baseline**, so nobody knows whether the extra agents helped.

## Interview angle

> **When do multi-agent systems outperform a single agent?** On breadth-first, parallelisable tasks with heavy reading, where separate contexts let more ground be covered.
>
> **What are their main costs?** Much higher token use, coordination failures, duplicated work and harder debugging.
>
> **How should agents coordinate?** Through shared artefacts and a clear decision owner, with limits on agent count, depth and total budget.

## My notes

<p class="empty">Nothing here yet.</p>
