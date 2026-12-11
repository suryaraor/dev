---
layout: concept
track: agentic
n: 14
slug: parallel-agents
title: "Running Agents in Parallel: Worktrees & Sessions"
gist: "Several agent sessions on separate git worktrees or containers let you run independent tasks at once without them overwriting each other."
layers: [container]
permalink: /agentic/parallel-agents/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Once one agent session works well, the next question is: why only one? While one agent writes tests for the payment module, another can update documentation and a third can try a risky refactor. The catch is that they must not share a working directory, or they will overwrite each other's files and confuse each other's builds.

**Git worktrees** solve this cheaply: several checkouts of the same repository, each on its own branch, sharing one `.git` store. Each agent gets its own worktree, branch and terminal. For stronger isolation, or for running many agents unattended, each can get its own container or cloud session instead.

**Words you'll meet below**

**Words you'll meet below**

- **Git worktree**: an extra working directory for the same repository, on its own branch.
- **Isolation**: separate files, branches, ports and databases per agent.
- **Fan-out session**: several agents started on independent tasks.
- **Merge conflict**: the cost of parallel agents touching the same code.
- **Review bandwidth**: the real limit on how many agents you can run usefully.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Running parallel agents changes the developer's day from doing one task to running several. The limit quickly becomes not compute but attention: how many plans and diffs you can review well.

**In this track.** When several agents cooperate on one job, see ({{ site.baseurl }}/agentic/multi-agent/); reviewing their output is ({{ site.baseurl }}/agentic/reviewing-agent-code/); isolation for safety is in ({{ site.baseurl }}/agentic/agent-security/).

**Where it shows up.** Independent tickets in one sprint, trying two approaches to the same problem, and large mechanical migrations split by module.

</details>

## The idea

- **Parallelise independent tasks only**: different modules, different files.
- **One worktree and branch per agent**; never two agents in one directory.
- **Separate runtime resources**: ports, local databases and Testcontainers names.
- **Try alternatives in parallel**: two approaches in two worktrees, keep the better one.
- **Match the number of agents to your review capacity**, not to your CPU count.
- **Merge often** to keep branches short and conflicts small.

## In code

```bash
# three tasks, three worktrees, three sessions
git worktree add ../orders-tests     -b agent/payment-tests
git worktree add ../orders-docs      -b agent/api-docs
git worktree add ../orders-refactor  -b agent/extract-pricing

(cd ../orders-tests    && claude "Raise PaymentService test coverage; see TASK.md")
(cd ../orders-docs     && claude "Update docs/api.md from the controllers")
(cd ../orders-refactor && SERVER_PORT=8083 claude "Extract pricing into its own module per SPEC.md")

git worktree list
git worktree remove ../orders-docs     # after merging
```

## Pitfalls & production gotchas

- **Two agents in the same directory**, editing and building over each other.
- **Shared local database or port**, producing confusing test failures.
- **More agents than you can review**, so unreviewed code piles up.
- **Long-lived agent branches** that drift and conflict.
- **Parallel agents on tightly coupled code**, creating merge pain.

## Interview angle

> **How do you run several coding agents on one repository safely?** Give each its own git worktree and branch, plus separate ports and databases.
>
> **What limits how many parallel agents are useful?** Human review capacity, and how independent the tasks really are.
>
> **Why try two approaches in parallel?** It is cheap with agents, and comparing working alternatives beats arguing about them.

## My notes

<p class="empty">Nothing here yet.</p>
