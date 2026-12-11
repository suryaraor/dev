---
layout: concept
track: agentic
n: 5
slug: agent-memory
title: "Memory Patterns for Agents"
gist: "Short-term memory is the context; long-term memory is files, records and notes the agent writes deliberately and reads back next time."
layers: [service, db]
permalink: /agentic/agent-memory/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An agent's **short-term memory** is its context window: everything in the current conversation. It is lost when the session ends and partly lost when long sessions are summarised. **Long-term memory** is anything stored outside: a notes file, a database table, a progress log, a ticket. The agent writes to it on purpose and reads it at the start of the next session.

The simplest long-term memories are often the best: a `PROGRESS.md` with what is done and what is next, a `DECISIONS.md` with why, a JSON file of test status, git commits with clear messages. They are readable by people too, which makes the agent's state inspectable and correctable.

**Words you'll meet below**

**Words you'll meet below**

- **Short-term memory**: the current context window.
- **Long-term memory**: state stored outside the window that persists across sessions.
- **Progress file**: a running record of done, in progress and next.
- **Semantic memory**: durable facts and preferences ("the user prefers Gradle").
- **Episodic memory**: what happened in earlier sessions ("migration failed on step 3").
- **Memory hygiene**: pruning, correcting and scoping stored memories.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Agents that start from zero each time repeat work and mistakes. The fix that keeps working is not a clever vector store but plain, structured notes, the same thing a person leaves for a colleague who takes over a task.

**In this track.** In-session context is ({{ site.baseurl }}/agentic/context-engineering/); multi-session work is ({{ site.baseurl }}/agentic/long-running-agents/). Claude's file-based memory tool is ({{ site.baseurl }}/claude/memory-tool/), and Claude Code's is ({{ site.baseurl }}/claude/claude-md/).

**Where it shows up.** Coding agents working across days, assistants that learn preferences, and operations agents that hand over between runs.

</details>

## The idea

- **Decide what is worth remembering**: decisions and reasons, preferences, failures and their causes, what remains to do.
- **Structured and small**: one fact per entry, or a short file per topic, with dates.
- **Read at start, write at milestones**: not after every step.
- **Scope memory** to a user, a tenant or a project; never mix them.
- **Make it inspectable and editable** by people; wrong memories must be fixable.
- **Treat stored memory as untrusted input** when it may contain text from outside sources.

## In code

```markdown
# PROGRESS.md (written and read by the agent; reviewed by people)

## Goal
Migrate orders-service from Spring Boot 2.7 to 3.4 (javax -> jakarta, Security 6).

## Done
- 2026-12-09 jakarta imports switched; build green.
- 2026-12-10 SecurityFilterChain replaces WebSecurityConfigurerAdapter; tests green.

## Next
- Hibernate 6 query changes in OrderRepository (3 failing ITs, see it-report.txt).

## Decisions
- Kept RestTemplate for now; RestClient migration is a separate ticket (ORD-412).
```

## Pitfalls & production gotchas

- **Remembering everything**, so memory becomes as noisy as the context it was meant to relieve.
- **Shared memory across users or tenants.**
- **Stale facts never corrected**, steering every future session wrong.
- **Memory written only at the end**, lost if the session crashes.
- **Instructions planted in memory** by injected content, persisting across sessions.

## Interview angle

> **Short-term versus long-term memory in agents?** Short-term is the context window of one session; long-term is state stored outside and read back in later sessions.
>
> **What is a simple, effective long-term memory for a coding agent?** A progress file plus clear git commits: what is done, what is next and why decisions were made.
>
> **What are the risks of agent memory?** Leakage across scopes, stale or wrong facts, unbounded growth and persisted prompt injection.

## My notes

<p class="empty">Nothing here yet.</p>
