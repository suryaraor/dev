---
layout: concept
track: claude
n: 19
slug: claude-code-ci
title: "Claude Code in CI: Headless Mode & GitHub Actions"
gist: "Run Claude Code without a terminal: scripted with claude -p, or triggered from pull requests and issues by the GitHub Action."
layers: [container]
permalink: /claude/claude-code-ci/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Claude Code does not need a person at the keyboard. **Headless mode** (`claude -p "<prompt>"`) runs one task non-interactively and prints the result, optionally as JSON, so scripts and pipelines can use it. The **GitHub Action** goes further: mention `@claude` in a pull request or issue, and an agent runs in your CI runner to answer, review or push a fix to a branch.

In CI nobody answers permission prompts, so everything must be decided in advance: which tools are allowed, which commands may run, how long it may take and what it may change. Treat it like any automation with write access: least privilege, logs and review.

**Words you'll meet below**

**Words you'll meet below**

- **Headless mode**: `claude -p`, one non-interactive run.
- **Output format**: `text`, `json` or `stream-json` for machine-readable results.
- **Allowed tools**: the explicit list of tools a headless run may use.
- **GitHub Action**: runs Claude Code in a workflow, triggered by mentions or events.
- **Max turns**: a limit on how many agent steps a run may take.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Once agents could act, the next step was letting them act on events: a new issue, a failing build, a PR. The safe pattern is the same as for any bot: narrow permissions, a branch rather than main, and a human merge.

**In this track.** The permission model is ({{ site.baseurl }}/claude/claude-code-permissions/); reviewing what the agent produces is ({{ site.baseurl }}/agentic/reviewing-agent-code/); safety in unattended runs is ({{ site.baseurl }}/agentic/agent-security/).

**Where it shows up.** PR review comments, fixing lint or test failures on a branch, triaging issues, generating release notes and scheduled maintenance tasks.

</details>

## The idea

- **Allow only what the job needs**: a reviewer needs read tools and `git diff`, not push.
- **Write to branches and PRs, never to main**; a human merges.
- **Keep secrets in the CI secret store**, scoped to the workflow.
- **Limit turns and time** so a confused run cannot spin for an hour.
- **Treat PR and issue text as untrusted input**: anyone who can comment can try to instruct the agent.
- **Parse JSON output** in scripts instead of scraping text.

## In code

{% raw %}
```yaml
# .github/workflows/claude.yml
name: claude
on:
  issue_comment: { types: [created] }
  pull_request_review_comment: { types: [created] }
permissions:
  contents: write
  pull-requests: write
  issues: write
jobs:
  claude:
    if: contains(github.event.comment.body, '@claude')
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```
{% endraw %}

```bash
# headless, in any pipeline step
claude -p "Summarise the risk in this diff for a release manager: $(git diff origin/main...HEAD --stat)" \
  --output-format json --allowedTools "Read,Grep,Glob" > risk.json
```

## Pitfalls & production gotchas

- **Workflows that let anyone trigger the agent** on a public repository with write tokens.
- **Broad tool permissions** in CI where nobody can intercept a bad command.
- **Pushing straight to main**, skipping review.
- **No limit on turns or cost** for scheduled runs.
- **Secrets printed in logs** by commands the agent ran.

## Interview angle

> **What changes when an agent runs in CI instead of a terminal?** Nobody approves actions, so permissions, tools and limits must be set up front, with least privilege.
>
> **How do you keep an `@claude` GitHub workflow safe?** Restrict who can trigger it, scope its token, work on branches and require human merges.
>
> **Why use JSON output in headless mode?** Scripts can parse results and status reliably instead of scraping text.

## My notes

<p class="empty">Nothing here yet.</p>
