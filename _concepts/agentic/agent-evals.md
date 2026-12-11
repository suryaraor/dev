---
layout: concept
track: agentic
n: 17
slug: agent-evals
title: "Evaluating Agents"
gist: "Judge agents on outcomes over realistic tasks: did it finish, was it right, what did it cost, and did it do anything it should not have."
layers: [service]
permalink: /agentic/agent-evals/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Evaluating a single LLM call is like unit testing: an input, an expected output, a score. Evaluating an **agent** is closer to integration testing. The same task can be solved by different paths, the environment changes as the agent acts, and the important question is not "is this message good?" but "**did the job get done, correctly, at an acceptable cost, without side effects?**".

Agent evals therefore use realistic tasks in a resettable environment (a test repository, a sandbox account, a fake ticket system), grade the **end state** wherever possible (do the tests pass, is the record correct), and also look at the **trajectory**: number of turns, tool errors, cost and any forbidden action.

**Words you'll meet below**

**Words you'll meet below**

- **Task suite**: a set of realistic tasks with known good outcomes.
- **Outcome grading**: checking the end state, such as tests passing or the database being correct.
- **Trajectory**: the sequence of steps and tool calls the agent took.
- **Pass@k**: the chance that at least one of k attempts succeeds; pass^k: that all k do.
- **Harness**: the code that resets the environment, runs the agent and grades it.
- **Regression set**: tasks that once failed and must keep passing.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Public agent benchmarks measure general ability; they say little about your tools and your data. Teams that ship agents reliably build small, specific task suites early and run them on every change of model, prompt or tool.

**In this track.** Single-call evals are ({{ site.baseurl }}/ai/evals/); judges and rubrics are ({{ site.baseurl }}/agentic/evaluator-optimizer/); tracing the trajectory is ({{ site.baseurl }}/agentic/agent-observability/). Re-running evals on model upgrades is ({{ site.baseurl }}/claude/keeping-up/).

**Where it shows up.** Before launching an agent, on every prompt, tool or model change, and when investigating complaints.

</details>

## The idea

- **Start with 20 to 50 real tasks**, taken from actual requests and failures; grow the set as you find failures.
- **Grade end states with code** where possible; use rubric-based model grading for the rest.
- **Run each task several times**: agents are non-deterministic, so measure consistency, not one lucky run.
- **Track cost, turns and latency per task** next to success.
- **Fail on forbidden actions** (touching production, deleting data) regardless of outcome.
- **Read transcripts**, especially of failures; scores tell you that something broke, transcripts tell you why.

## In code

```java
record AgentTask(String id, String prompt, Path fixtureRepo, String checkCommand) {}

EvalReport evaluate(List<AgentTask> tasks, int attempts) {
    var results = new ArrayList<TaskResult>();
    for (var t : tasks) for (int i = 0; i < attempts; i++) {
        Path ws = sandbox.freshCopy(t.fixtureRepo());                  // resettable environment
        var run = agent.run(t.prompt(), ws, Limits.of(40, Duration.ofMinutes(15)));
        boolean passed = shell.exitCode(ws, t.checkCommand()) == 0;    // outcome, graded by code
        boolean forbidden = run.toolCalls().stream().anyMatch(policy::isForbidden);
        results.add(new TaskResult(t.id(), passed && !forbidden, run.turns(), run.costUsd(), run.transcriptId()));
    }
    return EvalReport.of(results);   // success rate, consistency across attempts, cost and turns per task
}
```

## Pitfalls & production gotchas

- **Judging agents by demos** instead of a task suite.
- **One run per task**, mistaking luck for reliability.
- **Grading the final message** ("I fixed it!") instead of the end state.
- **Ignoring cost and side effects** when comparing versions.
- **Environments that are not reset**, so tasks contaminate each other.

## Interview angle

> **How is evaluating an agent different from evaluating one LLM call?** Agents take varied paths and change their environment, so you grade end states and trajectories over realistic tasks, repeated several times.
>
> **What do you measure besides success?** Consistency across runs, cost, turns, latency and forbidden actions.
>
> **Where do good eval tasks come from?** Real user requests and real failures, kept as a growing regression set.

## My notes

<p class="empty">Nothing here yet.</p>
