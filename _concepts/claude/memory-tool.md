---
layout: concept
track: claude
n: 10
slug: memory-tool
title: "The Memory Tool"
gist: "A file-based memory Claude reads and writes across sessions; you own the storage, it decides what is worth remembering."
layers: [service, db]
permalink: /claude/memory-tool/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Context is short-term memory: it vanishes when the session ends. The **memory tool** gives Claude long-term memory. It is a client tool: Claude issues commands like "view the memory directory", "create a file", "replace this line", and your code performs them against storage you control: a folder, a database table, an S3 bucket.

At the start of a task Claude checks its memory for relevant notes; as it works it records what it learned (the user's preferences, a project's conventions, what failed last time). The next session starts smarter. Because you implement the storage, you decide scoping, retention and who can see what.

**Words you'll meet below**

**Words you'll meet below**

- **Memory tool**: `memory_20250818`, a client tool with file-like commands under `/memories`.
- **Memory handler**: your implementation of view, create, edit and delete against real storage.
- **Scope**: whose memory this is: one user, one tenant, one project.
- **Path traversal**: a malicious path like `../../etc` escaping the memory root; you must block it.
- **Retention**: how long memories live and how users can delete them.
- **Episodic vs semantic memory**: what happened versus what is generally true.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Agents that forget everything repeat mistakes and re-ask questions. File-like memory turned out simpler and more inspectable than vector stores for agent notes, and it is the same pattern Claude Code uses with its memory files.

**In this track.** Design patterns for agent memory are in ({{ site.baseurl }}/agentic/agent-memory/); context within one session is ({{ site.baseurl }}/claude/compaction/). Claude Code's version is ({{ site.baseurl }}/claude/claude-md/).

**Where it shows up.** Personal assistants, support agents that remember a customer's setup, and coding agents that learn a repository's conventions.

</details>

## The idea

- **You own the storage**; Claude only issues commands. Scope every path to the current user or tenant.
- **Validate every path** against the memory root; reject traversal and absolute paths.
- **Keep memories small and topical**: one fact per file beats a growing diary.
- **Treat memory as untrusted input** on read; a poisoned memory is a prompt injection that persists.
- **Give users visibility and deletion**, as you would for any personal data.
- **Use the SDK helper** (`BetaMemoryToolHandler`) and plug in your own storage.

## In code

```java
// storage scoped to one user; paths validated in the handler
BetaMemoryToolHandler memory = new JdbcMemoryHandler(dataSource, currentUser.id());

MessageCreateParams create = MessageCreateParams.builder()   // beta MessageCreateParams
    .model("claude-opus-5-5")
    .maxTokens(8000L)
    .addTool(BetaMemoryTool20250818.builder().build())
    .addUserMessage("Set up the release notes for 4.2 the way I like them.")
    .build();

BetaToolRunner runner = client.beta().messages().toolRunner(
    ToolRunnerCreateParams.builder()
        .betaMemoryToolHandler(memory)          // memory commands handled automatically
        .initialMessageParams(create)
        .build());
for (BetaMessage m : runner) log.debug("turn: {}", m.stopReason());
```

## Pitfalls & production gotchas

- **One shared memory directory for all users**, leaking one customer's notes to another.
- **No path validation**, letting a crafted path read or overwrite files outside the root.
- **Unbounded growth**: thousands of stale notes that cost tokens on every view.
- **Storing secrets or personal data** in memory without retention rules.
- **Trusting remembered instructions** that came from an attacker in an earlier session.

## Interview angle

> **Who stores the data for Claude's memory tool?** Your application: Claude sends file-like commands and your handler executes them against your storage.
>
> **What security checks does a memory handler need?** Per-user scoping, path validation against traversal, size limits and treating stored content as untrusted.
>
> **Memory versus compaction?** Compaction keeps one long session inside the window; memory persists knowledge across sessions.

## My notes

<p class="empty">Nothing here yet.</p>
