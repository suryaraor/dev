---
layout: concept
track: agentic
n: 7
slug: orchestrator-workers
title: "Orchestrator–Workers & Subagents"
gist: "A lead model breaks a task into subtasks it could not predict in advance, hands them to workers with their own context, and combines the results."
layers: [service]
permalink: /agentic/orchestrator-workers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some tasks cannot be split in advance. Which files need changing depends on the feature; which sources to read depends on the question. In the **orchestrator–workers** pattern, a lead model (the **orchestrator**) looks at the task, decides the subtasks, delegates each to a **worker** (another model call or a full subagent), and combines what comes back.

Each worker starts with a fresh, focused context: only its subtask and the tools for it. That is the main benefit: heavy reading happens in the workers, and the orchestrator's context holds only plans and summaries. The cost is more tokens overall and the need to give workers clear, self-contained instructions.

**Words you'll meet below**

**Words you'll meet below**

- **Orchestrator**: the lead model that plans, delegates and synthesises.
- **Worker / subagent**: a model instance handling one subtask with its own context.
- **Delegation brief**: the task description sent to a worker: goal, scope, output format, limits.
- **Synthesis**: combining worker results into one answer.
- **Context isolation**: keeping each worker's reading out of the orchestrator's window.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Research systems found that a lead agent with parallel subagents explored much more ground than one agent alone, at several times the token cost. The pattern pays off for broad, parallelisable tasks and wastes money on narrow ones.

**In this track.** Fixed splitting is ({{ site.baseurl }}/agentic/chaining-routing/); the trade-offs of many agents are ({{ site.baseurl }}/agentic/multi-agent/); Claude Code's subagents are ({{ site.baseurl }}/claude/claude-code-extend/).

**Where it shows up.** Research across many sources, changes across many files, codebase exploration, due diligence and large document reviews.

</details>

## The idea

- **Use it when subtasks are unknown in advance and can run independently.**
- **Write delegation briefs like tickets**: objective, boundaries, what to return, how much effort.
- **Workers return conclusions, not transcripts**: short, structured results with sources.
- **Cheaper models for read-heavy workers** when quality holds.
- **Limit fan-out and depth**: a maximum number of workers, and workers that do not spawn their own.
- **The orchestrator verifies**: conflicting worker answers are resolved, not concatenated.

## In code

```java
record Subtask(String objective, String scope, String returnFormat) {}
record Plan(List<Subtask> subtasks) {}

Answer research(String question) {
    Plan plan = orchestrator.plan(question);                         // structured output
    var limited = plan.subtasks().stream().limit(6).toList();         // bounded fan-out

    List<String> findings;
    try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
        findings = limited.stream()
            .map(s -> exec.submit(() -> worker.run(s)))               // fresh context per worker
            .map(f -> { try { return f.get(); } catch (Exception e) { return "FAILED: " + e.getMessage(); } })
            .toList();
    }
    return orchestrator.synthesize(question, findings);              // only summaries come back
}
```

## Pitfalls & production gotchas

- **Orchestrating a task one call could do**, multiplying cost.
- **Vague briefs**, so workers duplicate each other or wander out of scope.
- **Workers returning raw dumps** that flood the orchestrator's context.
- **Unbounded recursion**: workers spawning workers.
- **Silent worker failures** treated as "nothing found".

## Interview angle

> **When is the orchestrator–workers pattern a good fit?** For tasks whose subtasks cannot be predicted in advance and can run independently, such as broad research or multi-file changes.
>
> **What is the main benefit of subagents?** Context isolation: each works in a fresh window and returns only a summary to the lead.
>
> **What makes delegation work?** Clear briefs with objective, scope, output format and limits, plus bounded fan-out.

## My notes

<p class="empty">Nothing here yet.</p>
