---
layout: concept
track: ai
n: 16
slug: agents
title: "Agents & Agentic Workflows"
gist: "Let the model plan and call tools in a loop towards a goal, but prefer simple, predictable workflows and add autonomy only where it pays."
layers: [service]
permalink: /ai/agents/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An **agent** is an LLM running in a loop: it looks at the goal and what's happened so far, decides on the next action (usually a tool call), observes the result, and repeats until done. That flexibility lets it handle tasks you can't fully script: investigating a failed shipment across three systems, or resolving a support ticket that needs several lookups.

Autonomy has costs: more tokens, more latency, less predictability, and more ways to go wrong. Many successful "agentic" systems are actually **workflows**: fixed sequences or branches where LLM calls do well-defined steps (classify, then route, then extract, then draft). The practical advice is to start with the simplest pattern that works and add autonomy only where a fixed flow genuinely can't cope.

**Words you'll meet below**

- **Agent**: an LLM choosing actions in a loop towards a goal.
- **Workflow**: predefined steps orchestrated by code, with LLM calls inside.
- **Prompt chaining**: one call's output feeds the next.
- **Routing**: classifying input and sending it to a specialised handler.
- **Orchestrator-workers**: one model splits work and delegates to others.
- **Evaluator-optimiser**: one call produces, another critiques, repeat.
- **Guardrails / budgets**: limits on steps, tools, cost and time.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Agents became practical as models improved at tool use and long tasks; coding agents and research agents are prominent examples. Anthropic's "Building effective agents" guidance distinguishes workflows from agents and recommends simple, composable patterns. Spring AI and LangChain4j both provide agentic building blocks.

**In this track.** Agents combine [tool calling]({{ site.baseurl }}/ai/tool-calling/), [MCP]({{ site.baseurl }}/ai/mcp/), [structured output]({{ site.baseurl }}/ai/structured-output/) and [memory]({{ site.baseurl }}/ai/chat-memory/); they need strong [evals]({{ site.baseurl }}/ai/evals/), [security]({{ site.baseurl }}/ai/llm-security/) and [observability]({{ site.baseurl }}/ai/llm-observability/). Orchestration ideas echo [sagas]({{ site.baseurl }}/micro/sagas/) from the microservices track.

**Where it shows up.** Support automation, ops assistants investigating incidents, back-office processing of documents, and coding assistants.

</details>

## The idea

Choose the least autonomous pattern that works:

1. **Single call** with good context (often enough).
2. **Workflow**: code-controlled chain or routing, each step a focused LLM call with validation.
3. **Agent loop**: model chooses tools until done, with budgets and checkpoints.

For agents:

- **Clear goal and stopping condition**.
- **Few, well-designed tools** with the user's permissions.
- **Budgets**: maximum steps, tokens, time; then hand off to a human.
- **Human approval** for consequential actions.
- **Trace every step** for debugging and audit.
- **Evaluate on realistic tasks**, including failure and adversarial cases.

## In code

```java
// a workflow (routing + focused steps), not a free agent
@Service
class TicketWorkflow {
    TicketOutcome handle(Ticket t) {
        Triage triage = classifier.prompt().user(t.text()).call().entity(Triage.class);   // small model
        return switch (triage.category()) {
            case SHIPPING -> shippingAgent.resolve(t);        // bounded agent with read-only order tools
            case REFUND   -> refundDraft.prepare(t);          // draft only; a human approves
            case OTHER    -> TicketOutcome.toHuman(t, triage);
        };
    }
}

// the bounded agent: tools + step limit
String result = chat.prompt()
    .system("Investigate the delivery problem. Use tools to check order, shipment and carrier status. "
          + "Stop when you can explain the status, or after 6 tool calls, and summarise for the customer.")
    .user(ticket.text())
    .tools(orderTools, shipmentTools, carrierTools)          // read-only tools, user-scoped
    .call()
    .content();
```

## Pitfalls & production gotchas

- **Agents where a workflow would do**, adding cost and unpredictability.
- **Unlimited loops** and runaway costs.
- **Too many tools**, confusing the model.
- **Write actions without approval**.
- **No step-level traces**, making failures impossible to diagnose.

## Interview angle

> **What is an AI agent?** An LLM that decides and executes actions (usually tool calls) in a loop until it reaches a goal.
>
> **Workflow vs agent?** A workflow has code-defined steps with LLM calls inside; an agent lets the model choose the steps. Workflows are more predictable; agents handle open-ended tasks.
>
> **How do you keep agents safe and affordable?** Limited, permission-scoped tools, step and cost budgets, human approval for risky actions, tracing, and evaluation.

## My notes

<p class="empty">Nothing here yet.</p>
