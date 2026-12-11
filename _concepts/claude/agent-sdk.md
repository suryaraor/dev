---
layout: concept
track: claude
n: 20
slug: agent-sdk
title: "The Claude Agent SDK"
gist: "Claude Code's harness as a library: the same loop, built-in tools, context management, hooks and subagents, inside your own program."
layers: [service, container]
permalink: /claude/agent-sdk/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Building a good agent harness is a lot of work: the loop, file and shell tools, permission checks, context management, session resumption and subagents. The **Claude Agent SDK** gives you the harness that powers Claude Code as a library for Python and TypeScript. You call `query()` with a prompt and options, and it drives the whole agent, streaming messages back as it works.

You still host it: it runs in your process, on your server or in your container, with whatever files and credentials you give it. That makes it a good fit for internal automation that needs a capable filesystem-and-shell agent: a migration bot, a documentation generator, a data-cleaning assistant. A Java backend usually calls it as a small sidecar service, or uses the Messages API or Managed Agents directly.

**Words you'll meet below**

**Words you'll meet below**

- **Agent SDK**: `claude-agent-sdk` (Python) and `@anthropic-ai/claude-agent-sdk` (TypeScript).
- **query()**: the entry point that runs an agent and streams its messages.
- **Built-in tools**: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch.
- **Allowed tools / permission mode**: what the agent may do without asking.
- **Custom tools**: your own functions exposed to the agent, often as an in-process MCP server.
- **Tool runner**: the plainer API SDK helper that loops over tools you define, with no built-in tools.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** There are four ways to build a Claude agent: write the loop yourself on the Messages API, let the API SDK's tool runner loop over your tools, embed the Agent SDK, or use Managed Agents, where Anthropic hosts both the loop and the sandbox. They differ in who owns the harness and who owns the infrastructure.

**In this track.** The hosted alternative is ({{ site.baseurl }}/claude/managed-agents/); the loop itself is ({{ site.baseurl }}/agentic/agent-loop/); when an agent is the right tool at all is ({{ site.baseurl }}/agentic/workflows-vs-agents/).

**Where it shows up.** Internal tooling, codebase automation, document pipelines, and products that embed a coding or research agent.

</details>

## The idea

- **Choose by who should own the harness and the hosting**: manual loop or tool runner (you own both, your tools only), Agent SDK (Claude Code's harness, you host), Managed Agents (Anthropic hosts both).
- **Grant tools deliberately**: start read-only, add editing and shell only where the job needs them.
- **Run it in an isolated working directory or container** with only the files and credentials the job requires.
- **Use hooks and permission callbacks** for audit and approvals, as in Claude Code.
- **Treat it like any service**: timeouts, logs of each tool call, cost per run.
- **From Java, call it over HTTP** as a small sidecar, or stay on the Messages API if your tools are already Java.

## In code

```python
# docs-bot.py: a small agent service your Java backend can call
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def update_docs(repo_dir: str) -> str:
    options = ClaudeAgentOptions(
        cwd=repo_dir,
        allowed_tools=["Read", "Grep", "Glob", "Edit"],    # no shell, no web
        permission_mode="acceptEdits",
        system_prompt="Keep docs/ in sync with the REST controllers. Edit only files under docs/.",
    )
    result = ""
    async for message in query(prompt="Update docs/api.md for any changed endpoints.", options=options):
        result = str(message)          # the last message carries the final summary
    return result

asyncio.run(update_docs("/work/orders-service"))
```

## Pitfalls & production gotchas

- **Confusing the Agent SDK with the API SDK's tool runner**; one is a full harness with built-in tools, the other loops over your tools only.
- **Running with the host's credentials and file system** instead of an isolated workspace.
- **Shell access for a job that only needs to read and edit text.**
- **No record of tool calls**, making failures impossible to diagnose.
- **Assuming a Java SDK exists for it**; plan a sidecar or another approach.

## Interview angle

> **What does the Claude Agent SDK give you?** Claude Code's agent harness as a library: the loop, built-in file, shell and web tools, context management, hooks and subagents.
>
> **Agent SDK versus Managed Agents?** With the SDK you host the harness and its environment; with Managed Agents Anthropic hosts the loop and a per-session sandbox.
>
> **How would a Spring backend use it?** Call a small Python or TypeScript service that runs the agent, or use the Messages API or Managed Agents directly from Java.

## My notes

<p class="empty">Nothing here yet.</p>
