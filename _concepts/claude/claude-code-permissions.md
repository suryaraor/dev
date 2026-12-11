---
layout: concept
track: claude
n: 16
slug: claude-code-permissions
title: "Permission Modes & Settings"
gist: "Decide what Claude Code may do without asking: allow and deny rules per tool and command, modes from plan-only to auto, all in versioned settings files."
layers: [client, container]
permalink: /claude/claude-code-permissions/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An agent that can run shell commands can also run `rm -rf` or `git push --force`. Claude Code therefore asks before acting, and lets you decide in advance what needs asking. **Permission rules** allow or deny specific tools and commands, for example allow `Bash(./mvnw test:*)`, deny `Read(./.env)`. **Permission modes** set the overall stance: ask for everything, accept file edits automatically, plan only, or run autonomously with a safety check on each action.

Rules live in **settings files**: your user settings, the project's shared `.claude/settings.json` (checked in), a personal local file (not checked in), and organisation-managed settings that individuals cannot override.

**Words you'll meet below**

**Words you'll meet below**

- **Allow / ask / deny rules**: per-tool patterns that pre-approve, prompt for or block actions.
- **Permission mode**: the session's default stance, for example default, accept edits, plan or auto.
- **Plan mode**: read-only exploration and planning, no changes.
- **Auto mode**: Claude acts without prompting while a classifier blocks risky actions.
- **Managed settings**: organisation policies that override user and project settings.
- **Sandboxing**: limiting the file system and network the agent's commands can reach.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Prompting for every command is safe but exhausting, and exhausted people click "yes" without reading. Well-chosen rules remove the noise for routine actions so that the prompts that remain get real attention.

**In this track.** Hooks can enforce rules in code ({{ site.baseurl }}/claude/claude-code-hooks/); the general design of approvals is ({{ site.baseurl }}/agentic/human-in-the-loop/); the threat model is ({{ site.baseurl }}/agentic/agent-security/).

**Where it shows up.** Every team rollout of Claude Code, and every CI or headless run where nobody is there to answer a prompt.

</details>

## The idea

- **Allow the routine, deny the dangerous, ask for the rest**: build and test commands allowed; secrets and force-push denied.
- **Check in shared project rules** so the whole team gets the same safe defaults.
- **Deny reads of secrets**: `.env`, key files, credential folders.
- **Use plan mode** for unfamiliar code and big changes; read the plan before switching to editing.
- **Run autonomous modes in isolated environments**: a container, a VM or a worktree without production credentials.
- **Organisations enforce through managed settings**, not through hope.

## In code

```json
{
  "permissions": {
    "allow": [
      "Bash(./mvnw -q test:*)",
      "Bash(./mvnw -q verify:*)",
      "Bash(git status)",
      "Bash(git diff:*)"
    ],
    "ask": [
      "Bash(git push:*)"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./secrets/**)",
      "Bash(git push --force:*)",
      "Bash(kubectl:*)"
    ]
  }
}
```

```bash
claude --permission-mode plan          # explore and plan only
```

## Pitfalls & production gotchas

- **Bypassing all permissions on a laptop** that holds cloud and production credentials.
- **Broad allow rules** such as `Bash(*)` that defeat the point of rules.
- **Prompt fatigue**: so many prompts that people approve without reading.
- **Assuming a deny rule covers every path to a secret**; scripts and other tools can still read files unless sandboxed.
- **No shared project settings**, so every developer configures safety differently.

## Interview angle

> **How do you make an agent both safe and not annoying?** Allow routine actions, deny dangerous ones, and ask only for the rest, so prompts stay meaningful.
>
> **Where should autonomous coding agents run?** In an isolated environment without production credentials: a container, VM or dedicated worktree.
>
> **What do managed settings add?** Organisation-wide policies that users and projects cannot override.

## My notes

<p class="empty">Nothing here yet.</p>
