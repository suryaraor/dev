---
layout: concept
track: agentic
n: 11
slug: agentic-coding-loop
title: "The Agentic Coding Loop: Explore, Plan, Code, Verify"
gist: "The working method that makes coding agents reliable: read before writing, agree a plan, make small changes, and prove each one works."
layers: [client, container]
permalink: /agentic/agentic-coding-loop/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Asking a coding agent to "just build it" works for small tasks and fails for real ones. The method that works mirrors how a careful senior engineer approaches unfamiliar code. **Explore**: read the relevant files, tests and history without changing anything. **Plan**: write down the approach, the files to touch and how to test it, and agree it with a person. **Code**: implement in small steps. **Verify**: run the build and tests, check behaviour, then commit with a clear message.

Each phase protects against a specific failure. Exploring prevents confident edits to the wrong place. Planning catches misunderstandings while they are cheap. Small steps keep diffs reviewable. Verification turns "looks right" into "is right".

**Words you'll meet below**

**Words you'll meet below**

- **Explore phase**: reading and searching only; no edits.
- **Plan**: a short written approach: files, steps, risks, how to test.
- **Plan mode**: a tool setting that enforces read-only planning.
- **Small step**: a change small enough to verify and review on its own.
- **Verification**: build, tests, a run of the app or a reproducible check.
- **Course correction**: interrupting and redirecting when the agent drifts.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Developers who get the most from coding agents describe the same shift: less typing, more specifying and checking. The loop is the developer's part of that collaboration.

**In this track.** Writing the task well is ({{ site.baseurl }}/agentic/task-specs/); verification is ({{ site.baseurl }}/agentic/tests-as-feedback/); reviewing the result is ({{ site.baseurl }}/agentic/reviewing-agent-code/). Claude Code's tooling for each phase is in ({{ site.baseurl }}/claude/claude-code/).

**Where it shows up.** Feature work, bug fixes, refactors and migrations with any coding agent.

</details>

## The idea

- **Explore first, explicitly**: "read X, Y and their tests; don't change anything yet".
- **Ask for a plan and read it**: this is the cheapest point to catch a wrong approach.
- **Thinking time for hard problems**: ask the agent to consider alternatives before committing to one.
- **One step, one verification**: build and test after each meaningful change.
- **Commit at green points** so you can roll back to the last good state.
- **Redirect early**: stop the agent the moment it heads the wrong way.
- **Fresh session for the next task**, so the last task's context does not mislead.

## In code

```text
1. Explore
   > Read PaymentService, PaymentController and PaymentServiceTest. Also git log -5 for
     payment/. Summarise how idempotency works today. Don't edit anything.
2. Plan
   > Plan how to add an Idempotency-Key header to POST /payments: storage, TTL, response
     replay, tests. List files and risks.
   (read it; push back on anything off)
3. Code
   > Implement step 1 of the plan only (the key store and its tests). Run ./mvnw -q test.
4. Verify and commit
   > All green. Commit with a message explaining why. Then step 2.
```

## Pitfalls & production gotchas

- **Skipping exploration**, so the agent invents patterns the codebase does not use.
- **Not reading the plan** and approving a wrong design.
- **One giant change** that cannot be reviewed or bisected.
- **"Done" without running anything.**
- **Letting a drifting session continue** instead of interrupting.

## Interview angle

> **How do you get reliable results from a coding agent?** Explore, plan, code in small steps and verify each one, with a person reviewing the plan and the diff.
>
> **Why separate planning from coding?** Misunderstandings are cheapest to fix before any code is written.
>
> **What should happen after each step?** A build and test run, and a commit when green.

## My notes

<p class="empty">Nothing here yet.</p>
