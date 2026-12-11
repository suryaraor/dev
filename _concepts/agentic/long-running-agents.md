---
layout: concept
track: agentic
n: 16
slug: long-running-agents
title: "Long-Running Agents"
gist: "Agents that work for hours or across many sessions need budgets, checkpoints, progress files and a clean way to resume after interruption."
layers: [service, container]
permalink: /agentic/long-running-agents/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A ten-turn agent fits in one request cycle. An agent that migrates a codebase, researches a market or processes a backlog may run for hours, across several context windows and sometimes several days. It meets problems a short agent never sees: the window fills, the process restarts, a rate limit pauses everything, the plan from hour one has drifted by hour five.

Long-running agents are designed like batch jobs: they have **budgets** (tokens, money, time), **checkpoints** (state saved after each unit of work), **progress records** a fresh session can pick up, and **resumability**, so that a crash costs minutes rather than the whole run.

**Words you'll meet below**

**Words you'll meet below**

- **Budget**: a cap on tokens, cost or wall-clock time for the whole run.
- **Task budget**: a token budget the model itself is told about, so it paces its work.
- **Checkpoint**: saved state after a unit of work, from which the run can resume.
- **Progress file**: a human-readable record of done, in progress and next.
- **Initializer session**: a first session that sets up the plan, environment and progress file for later ones.
- **Drift**: the run gradually moving away from the original goal.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Agents went from minutes to hours of autonomous work quickly. The engineering that makes this practical is old: it is how batch systems, workflow engines and long migrations have always been made robust.

**In this track.** Keeping one session's context healthy is ({{ site.baseurl }}/agentic/context-engineering/) and ({{ site.baseurl }}/claude/compaction/); durable notes are ({{ site.baseurl }}/agentic/agent-memory/); watching a long run is ({{ site.baseurl }}/agentic/agent-observability/).

**Where it shows up.** Codebase migrations, large refactors, research reports, data backfills and agents that run on a schedule.

</details>

## The idea

- **Break the work into units** with clear done-criteria (a module, a file batch, a question).
- **Checkpoint after every unit**: commit, write the progress file, record what is next.
- **Start each new session from the record**: read the progress file and git log, run the tests, then continue.
- **Budget everything**: hard limits in code, and a task budget the model can see so it finishes gracefully.
- **Re-anchor to the goal periodically**: reread the spec, compare progress against it.
- **Expect interruption**: idempotent steps, resumable state, retries with backoff.
- **Report progress** to people at milestones rather than only at the end.

## In code

```java
// a resumable driver: one unit of work per agent session, state in the database
void runMigration(UUID runId) {
    var run = runs.load(runId);                                  // survives restarts
    while (run.hasNextUnit() && run.spentUsd() < run.budgetUsd()) {
        var unit = run.nextUnit();                               // e.g. "module billing-core"
        var result = agent.work(unit, run.progressNotes(), Limits.of(60, Duration.ofMinutes(20)));
        run.record(unit, result.status(), result.summary(), result.costUsd());
        runs.save(run);                                          // checkpoint after each unit
        if (result.status() == Status.BLOCKED) { notify.owner(run, unit, result.summary()); break; }
    }
}
```

## Pitfalls & production gotchas

- **One giant session** that dies at hour three and loses everything.
- **No budget**, discovered on the invoice.
- **State only in the context window**, gone after compaction or a crash.
- **Non-idempotent steps** that double-apply after a resume.
- **Nobody told** until the run finishes or fails.

## Interview angle

> **How do you make an agent run safely for hours?** Split work into units, checkpoint after each, keep a progress record, enforce budgets and make steps idempotent.
>
> **How does a fresh session continue a long task?** By reading the progress file, the git history and the spec, running the tests, then picking the next unit.
>
> **Hard limit versus task budget?** A hard limit stops the run in code; a task budget tells the model how much it has so it paces itself and wraps up cleanly.

## My notes

<p class="empty">Nothing here yet.</p>
