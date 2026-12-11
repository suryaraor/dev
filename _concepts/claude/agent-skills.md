---
layout: concept
track: claude
n: 11
slug: agent-skills
title: "Agent Skills"
gist: "Folders of instructions, scripts and resources that Claude loads only when a task needs them: expertise on demand."
layers: [service, container]
permalink: /claude/agent-skills/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **skill** is a folder with a `SKILL.md` file: a name, a one-line description, and instructions for doing one kind of task well, plus any scripts, templates or reference files it needs. Only the short description sits in Claude's context all the time. When a task matches, Claude reads the full instructions, and opens the extra files only if it needs them.

This **progressive disclosure** lets an agent carry dozens of specialities (your release process, your company's report format, how to build a PowerPoint deck) without stuffing them all into every prompt. Skills work in Claude Code, in the Claude apps, and through the API with the code-execution container.

**Words you'll meet below**

**Words you'll meet below**

- **Skill**: a folder with `SKILL.md` and optional scripts and resources.
- **Frontmatter**: the `name` and `description` at the top of `SKILL.md`.
- **Progressive disclosure**: description always loaded, body on demand, extra files only when needed.
- **Trigger**: the description matching the task, which is what makes Claude open the skill.
- **Pre-built skills**: Anthropic's skills for documents such as Word, Excel, PowerPoint and PDF.
- **Custom skill**: your own, uploaded to the API or checked into a repository.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Teams kept pasting the same long instructions into prompts. Skills package that know-how once, version it like code, and load it only when relevant: the prompt-engineering equivalent of a library.

**In this track.** Skills in Claude Code sit beside subagents and hooks in ({{ site.baseurl }}/claude/claude-code-extend/); the general context-budget argument is ({{ site.baseurl }}/agentic/context-engineering/).

**Where it shows up.** Generating documents in house style, running a team's deployment checklist, data-analysis recipes, and coding conventions for a framework.

</details>

## The idea

- **The description is the trigger**: say what the skill does and when to use it, with the words users actually type.
- **Keep `SKILL.md` focused** on one job; split big areas into several skills.
- **Put deterministic work in scripts** the skill runs, rather than prose the model must follow perfectly.
- **Version skills in git** and review changes like code; they change agent behaviour.
- **Treat third-party skills like dependencies**: read them before installing; they can run code.

## In code

```markdown
---
name: release-notes
description: Write release notes for our Spring services from merged PRs. Use when asked for release notes, a changelog or "what shipped" for a version.
---

# Release notes

1. Run `scripts/merged_prs.sh <from-tag> <to-tag>` to list merged PRs with labels.
2. Group by label: Features, Fixes, Breaking changes, Internal (omit Internal).
3. One line per PR, user-facing wording, PR number at the end.
4. Breaking changes get a "What to do" sentence each.
5. Use the template in `template.md`. Never invent PRs that the script did not list.
```

```text
.claude/skills/release-notes/
  SKILL.md
  template.md
  scripts/merged_prs.sh
```

## Pitfalls & production gotchas

- **Vague descriptions** ("helps with docs") that never trigger, or trigger on everything.
- **Giant skills** that pull thousands of tokens in for a small task.
- **Instructions where a script belongs**, leaving exact steps to chance.
- **Installing skills from strangers** without reading the scripts they run.
- **Skills that contradict CLAUDE.md** or each other, leaving the model to guess.

## Interview angle

> **What is progressive disclosure in Agent Skills?** Only the name and description are always in context; the body and files load when a task needs them.
>
> **What makes a skill trigger reliably?** A specific description naming the task and the words users use for it.
>
> **Why put scripts inside a skill?** Deterministic steps run the same every time, instead of relying on the model to follow prose exactly.

## My notes

<p class="empty">Nothing here yet.</p>
