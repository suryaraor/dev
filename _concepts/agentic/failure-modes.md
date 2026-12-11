---
layout: concept
track: agentic
n: 22
slug: failure-modes
title: "Why Agents Fail"
gist: "Most agent failures fall into a few recognisable patterns: unclear goals, missing context, weak tools, no feedback, runaway loops and overreach; each has a known fix."
layers: [service]
permalink: /agentic/failure-modes/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Agent failures look varied in transcripts but repeat a small set of patterns. The agent solved the wrong problem because the goal was ambiguous. It invented an API because it never looked. It looped calling the same failing tool. It declared success without checking. It "helpfully" changed things nobody asked it to change. It ran out of context and forgot a constraint. It followed instructions hidden in a document.

Naming the pattern points to the fix, and the fixes are mostly in the system around the model (task, context, tools, feedback, limits, permissions) rather than in the model itself. Reading transcripts and sorting failures into these buckets is the most productive habit in agent engineering.

**Words you'll meet below**

**Words you'll meet below**

- **Goal misread**: solving a different problem from the one intended.
- **Hallucinated interface**: calling methods, fields or endpoints that do not exist.
- **Doom loop**: repeating the same failing action.
- **Premature victory**: claiming completion without verification.
- **Overreach**: changes or actions beyond the task.
- **Context loss**: forgetting constraints after long runs or compaction.
- **Error analysis**: reading failures and grouping them by cause.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Early on, agent failures were blamed on "the model isn't smart enough yet". With more capable models, the remaining failures are mostly engineering failures, which is good news: they can be fixed by engineers.

**In this track.** Each fix lives on its own page: ({{ site.baseurl }}/agentic/task-specs/), ({{ site.baseurl }}/agentic/context-engineering/), ({{ site.baseurl }}/agentic/tool-design/), ({{ site.baseurl }}/agentic/tests-as-feedback/), ({{ site.baseurl }}/agentic/long-running-agents/), ({{ site.baseurl }}/agentic/human-in-the-loop/) and ({{ site.baseurl }}/agentic/agent-security/). Measuring the effect is ({{ site.baseurl }}/agentic/agent-evals/).

**Where it shows up.** Every agent post-mortem, eval review and "why did it do that?" conversation.

</details>

## The idea

- **Goal misread**: state the goal with its reason and a checkable definition of done.
- **Hallucinated interfaces**: give it search and read tools and ask it to look before writing.
- **Doom loops**: actionable tool errors, a turn limit, and a rule to change approach after two identical failures.
- **Premature victory**: verification it must run (tests, checks), and Stop-time checks enforced in code.
- **Overreach**: narrow scope in the task, least-privilege tools, approvals on risky actions.
- **Context loss**: progress files, re-anchoring on the spec, and clearing stale context.
- **Injected instructions**: treat content as data, and break the lethal trifecta.
- **Do error analysis regularly**: read twenty failed transcripts, tally the causes, fix the biggest bucket first.

## In code

```text
Failure tally, support agent, week 49 (40 failed runs read)
  14  missing context      -> answered from memory; fix: retrieve policy before answering
   9  premature victory    -> said "refund issued" before the tool succeeded; fix: confirm from tool result
   7  doom loop            -> retried get_order with a wrong ID format; fix: actionable error + ID example
   6  overreach            -> offered discounts not in policy; fix: remove the free-text discount path
   4  goal misread         -> summarised instead of resolving; fix: clearer task framing in the system prompt
```

## Pitfalls & production gotchas

- **Blaming the model** and switching models instead of fixing the task, tools or context.
- **Fixing individual transcripts** with special-case prompt lines, which pile up into cruft.
- **No error analysis**, so the same failure bucket stays the largest for months.
- **Measuring only success rate**, without knowing why runs fail.
- **Letting fixes go untested** against the eval set.

## Interview angle

> **Name common reasons agents fail.** Unclear goals, missing context, hallucinated interfaces, loops, unverified success, overreach, context loss and prompt injection.
>
> **How do you improve an agent systematically?** Read failed transcripts, group them by cause, fix the largest group in the system around the model, and confirm with evals.
>
> **Why are most remaining failures engineering problems?** With capable models, failures come mostly from the task, context, tools, feedback and limits the system provides.

## My notes

<p class="empty">Nothing here yet.</p>
