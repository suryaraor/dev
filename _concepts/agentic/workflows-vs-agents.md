---
layout: concept
track: agentic
n: 1
slug: workflows-vs-agents
title: "Workflows vs Agents"
gist: "A workflow is LLM calls in a path your code decides; an agent decides its own next step. Use the simplest one that does the job."
layers: [service]
permalink: /agentic/workflows-vs-agents/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Agent" is used for almost anything with an LLM in it. A useful distinction: in a **workflow**, your code decides the steps (classify, then retrieve, then draft, then check) and the model fills in each step. In an **agent**, the model decides what to do next: which tool to call, whether to look further, when it is finished. Your code supplies tools and limits and runs the loop.

Workflows are predictable, cheap and easy to test. Agents handle open-ended tasks that you cannot map out in advance, such as debugging an unfamiliar failure or researching a question across many sources, at the price of more cost, more latency and less predictability. Most production features should start as a single call or a workflow, and become agents only when the task really needs it.

**Words you'll meet below**

**Words you'll meet below**

- **Single call**: one prompt, one answer: classification, extraction, summarising.
- **Workflow**: several LLM calls in a sequence or graph defined by code.
- **Agent**: a model using tools in a loop, choosing its own next steps.
- **Autonomy**: how much of the path the model decides.
- **Agentic system**: the umbrella term covering both workflows and agents.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The first wave of agent frameworks put autonomy everywhere and produced demos that failed in production. The lasting lesson, popularised in Anthropic's guidance on building effective agents, is to add autonomy only where it pays for itself.

**In this track.** Workflow patterns are ({{ site.baseurl }}/agentic/chaining-routing/), ({{ site.baseurl }}/agentic/orchestrator-workers/) and ({{ site.baseurl }}/agentic/evaluator-optimizer/); the agent loop itself is ({{ site.baseurl }}/agentic/agent-loop/). The earlier overview is ({{ site.baseurl }}/ai/agents/).

**Where it shows up.** Every design discussion that starts with "let's build an agent for this".

</details>

## The idea

- **Ask four questions before building an agent**: is the task complex and hard to specify in advance? Is the outcome worth the extra cost and latency? Can the model actually do it? Can mistakes be caught and undone?
- **If any answer is no, use a single call or a workflow.**
- **Workflows win on predictability**: each step can be tested, logged and tuned separately.
- **Agents win on open-ended work**: when the number and kind of steps depend on what is found along the way.
- **Mix them**: a workflow can contain an agent step, and an agent can call a workflow as a tool.
- **Start simple and add autonomy only when an eval shows the simpler design falls short.**

## In code

```java
// a workflow: the path is fixed in code; each step is one focused call
RefundDecision handle(Email email) {
    var ticket = classifier.classify(email);              // single call, structured output
    if (ticket.category() != Category.REFUND) return RefundDecision.notApplicable();
    var order = orders.find(ticket.orderId());             // plain Java, no model
    var draft = drafter.draftReply(ticket, order);          // single call
    return policyCheck.verify(draft, order);                // rules in code, not in the prompt
}

// an agent: the model chooses the path; code provides tools, limits and the loop
String investigate(String incident) {
    return agentLoop.run(incident,
        List.of(searchLogs, queryMetrics, readRunbook, listDeploys),
        Limits.of(25 /* turns */, Duration.ofMinutes(10)));
}
```

## Pitfalls & production gotchas

- **Agents for fixed processes** that a ten-line workflow would do more cheaply and reliably.
- **Workflows for open-ended tasks**, growing endless special cases.
- **No limits on agent loops**: turns, time, cost.
- **Choosing by fashion** rather than by an eval and the four questions.
- **Framework layers that hide the prompts**, making failures hard to debug.

## Interview angle

> **What is the difference between a workflow and an agent?** In a workflow code decides the steps; in an agent the model decides its next action in a loop.
>
> **When is an agent justified?** When the task is open-ended, valuable enough to pay for, within the model's ability, and its mistakes can be caught and recovered.
>
> **Why start with the simplest design?** Predictability, cost and testability; autonomy should be added only where it measurably helps.

## My notes

<p class="empty">Nothing here yet.</p>
