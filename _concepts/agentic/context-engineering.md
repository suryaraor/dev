---
layout: concept
track: agentic
n: 4
slug: context-engineering
title: "Context Engineering"
gist: "The model knows only what is in its window; deciding what goes in, in what order, and what stays out is most of the work."
layers: [service]
permalink: /agentic/context-engineering/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Prompt engineering asked "how should I word the instruction?". **Context engineering** asks the bigger question: of everything that could go into the model's window (instructions, tool definitions, retrieved documents, conversation history, tool results, memory), what should be there for this step, in what order, and in what form?

The window is large but attention is not unlimited. Irrelevant or stale material makes answers worse, costs money on every turn, and in long agent runs crowds out what matters. Good agents load information **just in time** (search, then read the relevant file), keep stable material first for caching, summarise or drop what is finished, and store durable facts outside the window.

**Words you'll meet below**

**Words you'll meet below**

- **Context window**: everything the model sees in one request.
- **Just-in-time context**: fetching details when needed instead of loading everything up front.
- **Context rot**: quality falling as the window fills with irrelevant or stale content.
- **Progressive disclosure**: summaries first, details on demand (skills, file trees, search).
- **Sub-agent isolation**: doing heavy reading in a separate context and returning a summary.
- **Structured note-taking**: the agent writing progress and decisions to files it can reread.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** As agents ran longer, teams found that most failures came not from the model's ability but from what it was shown: too much, too little, outdated or out of order. Managing the window became an engineering discipline of its own.

**In this track.** The tools are ({{ site.baseurl }}/agentic/tool-design/); memory across sessions is ({{ site.baseurl }}/agentic/agent-memory/); the Claude features that implement it are ({{ site.baseurl }}/claude/compaction/), ({{ site.baseurl }}/claude/prompt-caching/) and ({{ site.baseurl }}/claude/agent-skills/).

**Where it shows up.** Every agent and every long conversation; it is the main difference between demos and products.

</details>

## The idea

- **Smallest set of high-signal tokens**: include what this step needs, not everything that might help.
- **Order for caching and attention**: stable instructions and tools first, documents next, the current task last.
- **Load just in time**: give the agent search and read tools instead of pasting the whole codebase.
- **Clear what is finished**: old tool results, resolved sub-tasks.
- **Isolate heavy reading in sub-agents** and bring back conclusions only.
- **Write durable state to files or memory**: plans, decisions, open questions.
- **Clear, direct system prompts**: explain goals and the reasons behind rules, at the right altitude, neither vague nor a brittle checklist.

## In code

```java
// assembling context deliberately, in a fixed order
List<TextBlockParam> system = List.of(
    cached(STABLE_INSTRUCTIONS),                 // goals, rules and why; never changes per request
    cached(toolUsageGuide));                     // how our tools fit together

List<ContentBlockParam> user = new ArrayList<>();
user.add(text("Current plan (from plan.md):\n" + planStore.read(taskId)));     // durable state
user.add(text("Relevant files (top 3 by search):\n" + search.topFiles(task, 3))); // just in time
user.add(text("Task: " + task));                                               // the question last
```

## Pitfalls & production gotchas

- **Dumping everything in** because the window is big, and getting worse answers.
- **Timestamps and per-request data at the top**, breaking the cache.
- **Long-finished tool results** carried for a hundred turns.
- **Instructions without reasons**, which the model applies too literally or too loosely.
- **Critical facts only in context**, lost when it is summarised.

## Interview angle

> **What is context engineering?** Deciding what goes into the model's window at each step, in what order and form, and what stays out or is stored elsewhere.
>
> **Why can more context make answers worse?** Irrelevant or stale material dilutes attention and buries the important parts; it also costs more.
>
> **How do agents get information just in time?** Through search and read tools, sub-agents and progressive disclosure, rather than preloading everything.

## My notes

<p class="empty">Nothing here yet.</p>
