---
layout: concept
track: claude
n: 18
slug: claude-code-extend
title: "Extending Claude Code: Skills, Subagents, Slash Commands & Plugins"
gist: "Package your team's know-how as skills and commands, delegate side tasks to subagents with their own context, and share it all as plugins."
layers: [client]
permalink: /claude/claude-code-extend/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Out of the box Claude Code is a general coding agent. Four extension points make it yours. **Skills** hold instructions and scripts for a kind of task, loaded when relevant. **Slash commands** are prompts you trigger by name, such as `/release-notes 4.2`. **Subagents** are specialised helpers with their own system prompt, tool list and fresh context, to which the main agent delegates work such as "search the codebase for every caller of this method". **Plugins** bundle skills, commands, subagents, hooks and MCP servers so a team can install them in one step.

The common thread is context management: each extension brings in exactly the instructions or the separate context a task needs, instead of loading everything all the time.

**Words you'll meet below**

**Words you'll meet below**

- **Skill**: `.claude/skills/<name>/SKILL.md`, loaded when its description matches.
- **Slash command**: a named prompt, run as `/name args`.
- **Subagent**: `.claude/agents/<name>.md` with its own prompt, tools and model.
- **Fresh context**: a subagent starts clean and returns only a summary.
- **Plugin**: a bundle of skills, agents, hooks and MCP servers.
- **Marketplace**: a catalogue from which plugins are installed.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every team ends up with private habits: how they review, how they release, what they check before merging. Extensions turn those habits into versioned, shareable assets that every developer's agent uses the same way.

**In this track.** Skills in general are ({{ site.baseurl }}/claude/agent-skills/); hooks are ({{ site.baseurl }}/claude/claude-code-hooks/); why subagents help is the orchestrator pattern in ({{ site.baseurl }}/agentic/orchestrator-workers/).

**Where it shows up.** Code-review agents, release and migration recipes, test-writing helpers, codebase explorers and team plugin bundles.

</details>

## The idea

- **Skill when it is know-how, command when it is a trigger, subagent when it needs its own context, hook when it must always happen.**
- **Subagents protect the main context**: heavy reading happens in the subagent; only conclusions come back.
- **Restrict subagent tools**: a reviewer needs read and search, not edit and shell.
- **Pick cheaper models for read-heavy subagents** where quality holds.
- **Share through plugins and the repository**, so new team members get the same setup.

## In code

```markdown
---
name: spring-reviewer
description: Reviews Spring Boot changes for transaction, security and JPA mistakes. Use after a feature is implemented, before committing.
tools: Read, Grep, Glob, Bash(git diff:*)
model: sonnet
---

You review the current git diff of a Spring Boot 3.4 service. Check, in order:
1. @Transactional on private or self-invoked methods (proxy bypass).
2. Lazy associations accessed outside a transaction; N+1 queries in loops.
3. Endpoints without authorization rules; user input reaching queries unvalidated.
Report findings as file:line, the problem, and a concrete fix. Say "no findings" if none.
```

```text
.claude/
  agents/spring-reviewer.md
  skills/release-notes/SKILL.md
  settings.json
```

## Pitfalls & production gotchas

- **Subagents with every tool**, turning a reviewer into something that edits code.
- **Overlapping skills and commands** with conflicting instructions.
- **Installing plugins without reading them**; they can include hooks and MCP servers that run code.
- **Delegating tiny tasks to subagents**, paying start-up cost for no context benefit.
- **Personal extensions never shared**, so the team's results vary person to person.

## Interview angle

> **When do you use a subagent rather than doing the work in the main session?** When the task needs lots of reading or a different focus; the subagent's fresh context keeps the main one clean and returns only the result.
>
> **Skill versus slash command?** A skill is know-how loaded when relevant; a command is a prompt you trigger explicitly by name.
>
> **What is a plugin for?** Bundling skills, commands, subagents, hooks and MCP servers so a team can install a shared setup at once.

## My notes

<p class="empty">Nothing here yet.</p>
