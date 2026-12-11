---
layout: concept
track: agentic
n: 15
slug: reviewing-agent-code
title: "Reviewing Agent-Written Code"
gist: "Agent code compiles and looks plausible; review it for what plausibility hides: wrong assumptions, weakened tests, needless sprawl and security slips."
layers: [client]
permalink: /agentic/reviewing-agent-code/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Agent-written code is usually well-formatted, commented and passes the tests it was given. That is exactly why review matters: it **looks** finished. The mistakes are of a different kind from a tired human's typos: a confident assumption about how a method behaves, a test quietly changed to match the bug, a helper class that duplicates one already in the codebase, an over-general abstraction, a missing authorisation check on a new endpoint.

Reviewing well means knowing those patterns, reading the plan and the diff together, and using automation (tests, static analysis, a second agent as reviewer) so human attention goes where judgement is needed.

**Words you'll meet below**

**Words you'll meet below**

- **Plausible code**: code that looks right and compiles but encodes a wrong assumption.
- **Test tampering**: changing assertions so a wrong implementation passes.
- **Sprawl**: unnecessary files, abstractions or rewrites beyond the task.
- **Reviewer agent**: a separate agent, with fresh context, that reviews the diff.
- **Provenance**: knowing which changes came from an agent, and from which task.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Code review was built for code written slowly by people. With agents producing much more code much faster, review becomes the main quality gate, and it has to be both faster and better aimed.

**In this track.** The upstream habits that make review easier are ({{ site.baseurl }}/agentic/task-specs/) and ({{ site.baseurl }}/agentic/tests-as-feedback/); CI review automation is ({{ site.baseurl }}/claude/claude-code-ci/).

**Where it shows up.** Every pull request that an agent contributed to.

</details>

## The idea

- **Read the plan, then the diff**: does the change do what was agreed, and only that?
- **Read test changes first**: weakened assertions and deleted cases are the top red flag.
- **Check assumptions at boundaries**: transactions, null handling, time zones, concurrency, external API behaviour.
- **Look for duplication** of existing utilities and for unnecessary abstractions.
- **Security pass on anything user-facing**: authorisation on new endpoints, input validation, secrets, logging of personal data.
- **Use a reviewer agent and static analysis first**, then spend your time on design and intent.
- **Keep PRs small**; ask the agent to split large ones.

## In code

```text
Review checklist for agent PRs
[ ] Matches the agreed plan; nothing extra (no drive-by refactors)
[ ] Test diffs: no weakened assertions, no deleted cases, new tests fail without the fix
[ ] New endpoints: @PreAuthorize or equivalent, input validated, errors mapped
[ ] Transactions: no @Transactional on private or self-invoked methods
[ ] No new dependency without a reason in the PR
[ ] No duplicate of an existing helper (search before accepting a new util class)
[ ] Logs: no tokens, passwords or personal data
```

## Pitfalls & production gotchas

- **Approving because tests are green**, when the tests were edited to pass.
- **Skimming large agent PRs** that should have been split.
- **Reviewing style instead of assumptions**; formatting is rarely the problem.
- **Trusting confident comments** that describe what the code does not do.
- **No marker of agent involvement**, making later investigation harder.

## Interview angle

> **What do you look for first in an agent-written PR?** Changes to tests, then whether the diff matches the agreed plan and nothing more.
>
> **How is reviewing agent code different from reviewing a person's?** Agent mistakes are plausible: wrong assumptions, test tampering and sprawl rather than typos.
>
> **How do you scale review with agents writing more code?** Small PRs, automated checks and reviewer agents first, with human attention on design, intent and security.

## My notes

<p class="empty">Nothing here yet.</p>
