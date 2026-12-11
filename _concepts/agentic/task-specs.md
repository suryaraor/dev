---
layout: concept
track: agentic
n: 12
slug: task-specs
title: "Writing Tasks & Specs for Agents"
gist: "The quality of an agent's work is bounded by the task it was given: state the goal, the context, the constraints and what done looks like."
layers: [client]
permalink: /agentic/task-specs/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An agent cannot ask the hallway question "what did you mean?" unless you let it. Whatever you leave unsaid, it fills in with plausible guesses. A good task, like a good ticket, states the **goal** (why, not just what), the **context** (where the relevant code or data is), the **constraints** (what must not change, which libraries to use) and the **definition of done** (which tests pass, what the output looks like).

For larger work a short **spec** written first, sometimes by the agent and reviewed by you, keeps a long run on track. It becomes the reference the agent rereads, and the checklist you review against.

**Words you'll meet below**

**Words you'll meet below**

- **Goal**: the outcome and the reason for it.
- **Constraint**: a rule the solution must respect.
- **Definition of done**: concrete, checkable completion criteria.
- **Spec**: a short design document for a larger change.
- **Acceptance test**: a test that encodes the definition of done.
- **Ambiguity budget**: what you deliberately leave to the agent's judgement.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** As models got more capable, the bottleneck moved from the model's skill to the clarity of the request. Prompts written as micromanaging checklists for older models often do worse than clear goals with reasons.

**In this track.** The loop that uses the spec is ({{ site.baseurl }}/agentic/agentic-coding-loop/); turning done-criteria into tests is ({{ site.baseurl }}/agentic/tests-as-feedback/); project-wide context belongs in ({{ site.baseurl }}/claude/claude-md/).

**Where it shows up.** Every agent task, from a one-line fix to a week-long migration.

</details>

## The idea

- **Lead with the goal and why**: "so that mobile clients can resume uploads" guides many small decisions.
- **Point at context**: files, endpoints, prior PRs, examples to imitate.
- **List hard constraints**: public API unchanged, no new dependencies, Java 21 features allowed.
- **Make done checkable**: tests to add or pass, commands to run, sample input and output.
- **Say what to do when unsure**: ask, or choose and note the assumption.
- **Explain reasons instead of shouting rules**; the model generalises from reasons.
- **For big work, spec first**: agree the spec, then implement against it.

## In code

```markdown
## Task: resumable uploads for /files

Goal: mobile clients on bad networks lose large uploads. Let them resume from the last
received byte, so a 2 GB video does not restart from zero.

Context: FileController, StorageService (S3), FileControllerIT. Follow the style of
the existing multipart endpoint.

Constraints:
- Existing POST /files behaviour unchanged (clients depend on it).
- No new libraries; use the S3 multipart API already on the classpath.
- Upload state in PostgreSQL (Flyway migration), not in memory.

Done when:
- New tests: resume after a cut at 50%, duplicate chunk ignored, expired upload rejected.
- ./mvnw -q verify -Pit green.
- docs/api.md updated with the new endpoints.

If something is ambiguous, pick the simpler option and list the assumption in the PR.
```

## Pitfalls & production gotchas

- **One-line tasks for multi-day work**, so the agent guesses the design.
- **Constraints left in your head**: the agent adds a library you have banned.
- **"Make it better" with no definition of done.**
- **Capitalised commands without reasons**, applied too literally.
- **Spec and code drifting apart** during a long run.

## Interview angle

> **What should a task for a coding agent include?** Goal and reason, pointers to context, hard constraints and a checkable definition of done.
>
> **Why explain the reason behind a rule?** The model applies reasons sensibly to cases the rule did not foresee.
>
> **When is a written spec worth it?** For multi-step or multi-day work, where it anchors the agent and gives you a review checklist.

## My notes

<p class="empty">Nothing here yet.</p>
