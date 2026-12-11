---
layout: concept
track: claude
n: 17
slug: claude-code-hooks
title: "Hooks"
gist: "Shell commands Claude Code runs at fixed points (before a tool, after an edit, at the end of a turn) to enforce rules deterministically."
layers: [client, container]
permalink: /claude/claude-code-hooks/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Instructions in CLAUDE.md are followed most of the time. Some rules must hold every time: format code after each edit, never touch migration files, run the tests before saying "done". **Hooks** make that deterministic. A hook is a command that Claude Code runs automatically at a lifecycle event, such as before a tool call, after a tool call, when a prompt is submitted, or when Claude is about to stop.

A hook receives the event as JSON on standard input. It can allow the action, block it with a reason that Claude reads and acts on, or add context. Because hooks are your code, they are as reliable as any script in your build.

**Words you'll meet below**

**Words you'll meet below**

- **Hook event**: when a hook fires, for example PreToolUse, PostToolUse, UserPromptSubmit, Stop or SessionStart.
- **Matcher**: a pattern naming the tools a hook applies to, for example the Edit and Write tools.
- **Blocking**: a PreToolUse hook that exits with code 2 to stop the call; its stderr goes back to Claude.
- **Hook input**: JSON on stdin with the tool name, its arguments and session details.
- **Deterministic guardrail**: a rule enforced by code rather than by the model's judgement.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Git hooks and CI gates exist because "remember to run the formatter" fails. Agent hooks are the same idea moved to the moment the agent acts, so mistakes are caught in seconds instead of in review.

**In this track.** Hooks complement permission rules ({{ site.baseurl }}/claude/claude-code-permissions/) and the other extension points ({{ site.baseurl }}/claude/claude-code-extend/). Verification as a design principle is ({{ site.baseurl }}/agentic/tests-as-feedback/).

**Where it shows up.** Auto-formatting, protected paths, secret scanning on edits, running fast tests before the agent stops, and notifications when a long task needs attention.

</details>

## The idea

- **Use hooks for must-always rules**; use CLAUDE.md for guidance.
- **PreToolUse to block**: protected files, dangerous commands, edits outside the module.
- **PostToolUse to fix up**: format and lint the edited file, then report problems back.
- **Stop hooks to verify**: run fast checks before the agent may finish; a failing check sends it back to work.
- **Keep hooks fast and quiet**; slow hooks make every step slow.
- **Hooks run with your permissions**: review project hooks before trusting a repository.

## In code

```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Edit|Write",
        "hooks": [ { "type": "command", "command": ".claude/hooks/protect-migrations.sh" } ] }
    ],
    "PostToolUse": [
      { "matcher": "Edit|Write",
        "hooks": [ { "type": "command", "command": "./mvnw -q spotless:apply" } ] }
    ]
  }
}
```

```bash
#!/usr/bin/env bash
# .claude/hooks/protect-migrations.sh: merged Flyway migrations are append-only
path=$(jq -r '.tool_input.file_path // empty')
if [[ "$path" =~ src/main/resources/db/migration/V.*\.sql$ ]] && git ls-files --error-unmatch "$path" >/dev/null 2>&1; then
  echo "Do not edit a committed migration ($path). Add a new V<next>__*.sql instead." >&2
  exit 2     # block; the message goes back to Claude
fi
exit 0
```

## Pitfalls & production gotchas

- **Slow hooks** (a full build after every edit) that make sessions crawl.
- **Silent failures**: a hook that errors without a clear message, leaving the agent confused.
- **Running untrusted project hooks** from a repository you just cloned.
- **Using hooks for judgement calls** that belong in instructions.
- **Stop hooks that can never pass**, trapping the agent in a loop.

## Interview angle

> **Why use a hook instead of an instruction in CLAUDE.md?** Hooks are code and run every time; instructions are followed most of the time.
>
> **How does a hook block an action?** A PreToolUse hook exits with a blocking code and writes a reason, which Claude receives and acts on.
>
> **Give a good use of a Stop hook.** Running fast tests or lint before the agent may finish, so it fixes failures before reporting.

## My notes

<p class="empty">Nothing here yet.</p>
