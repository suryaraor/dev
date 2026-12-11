---
layout: concept
track: claude
n: 14
slug: claude-code
title: "Claude Code: The Agentic Coding Tool"
gist: "An agent in your terminal and IDE that reads the codebase, edits files, runs commands and tests, and works in a loop until the task is done."
layers: [client, container]
permalink: /claude/claude-code/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Claude Code** is Anthropic's agentic coding tool. You run `claude` in a repository (or use it from VS Code, JetBrains, the desktop app or the web) and describe a task in plain words: "add pagination to the orders endpoint and cover it with tests". It explores the code, proposes a plan, edits files, runs Maven or Gradle, reads the failures and fixes them, then reports what it did.

It is not autocomplete. It is the agent loop from this track applied to software: a model with tools (read, search, edit, shell, web) and a harness that manages context, permissions and history. The skill it rewards is the same as with a capable new colleague: clear goals, good context and a way to check the work.

**Words you'll meet below**

**Words you'll meet below**

- **Session**: one conversation with Claude Code in a working directory.
- **Built-in tools**: Read, Edit, Write, Bash, Grep, Glob, web search and fetch, and more.
- **Plan mode**: Claude explores and proposes a plan without changing anything.
- **Checkpoint / rewind**: restore code and conversation to an earlier point.
- **/compact and /clear**: summarise or reset the conversation context.
- **Surfaces**: terminal CLI, IDE extensions, desktop app and web.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Coding assistants went from completing lines, to answering in a chat panel, to acting: running the build, the tests and git. Claude Code is in the third group, which changes the developer's job from typing code to directing and verifying work.

**In this track.** Project memory is ({{ site.baseurl }}/claude/claude-md/); permissions are ({{ site.baseurl }}/claude/claude-code-permissions/); automation is ({{ site.baseurl }}/claude/claude-code-hooks/) and ({{ site.baseurl }}/claude/claude-code-ci/). The working method behind good sessions is ({{ site.baseurl }}/agentic/agentic-coding-loop/).

**Where it shows up.** Feature work, bug fixing, refactors across many files, test writing, migrations (Java 17 to 21, Boot 2 to 3), code review and codebase questions.

</details>

## The idea

- **Give it a way to verify**: a test command, a failing test, an expected output. Agents that can check their work do far better.
- **Explore, then plan, then code**: ask it to read the relevant code and propose a plan before editing anything non-trivial.
- **Be specific**: name the files, the constraints and what "done" means.
- **Keep sessions focused**: one task per session; `/clear` between unrelated tasks so old context does not mislead.
- **Interrupt early** when it heads the wrong way; redirecting is cheaper than undoing.
- **Review the diff like a colleague's PR**; you are still the owner of what merges.

## In code

```bash
cd orders-service
claude                                   # start an interactive session

# inside the session
> Read OrderController, OrderService and their tests. Plan how to add cursor pagination
  to GET /orders (page size max 100). Don't edit yet.
> The plan looks right. Implement it, add tests for the empty, first-page and
  last-page cases, and run ./mvnw -q test until green.
> /compact                               # summarise when the context gets long
```

```bash
claude -p "Explain how retries are configured in this service" --output-format text   # one-shot, no session
```

## Pitfalls & production gotchas

- **Vague asks** ("improve the code") that produce sprawling, unreviewable diffs.
- **No test or build command available**, so the agent cannot check itself.
- **One endless session** across unrelated tasks, with stale context steering new work.
- **Approving every command without reading** on a machine with production credentials.
- **Merging without review** because "the tests passed".

## Interview angle

> **How is an agentic coding tool different from code completion?** It runs a loop with tools: it reads code, edits files, runs commands and tests, and iterates on the results.
>
> **What single thing most improves an agent's coding results?** A reliable way to verify its work, such as tests or a reproducible check.
>
> **How do you keep a long Claude Code session effective?** One task per session, compact or clear context, and redirect early.

## My notes

<p class="empty">Nothing here yet.</p>
