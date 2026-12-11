---
layout: concept
track: agentic
n: 18
slug: agent-observability
title: "Tracing, Logs & Cost for Agents"
gist: "Record every model call and tool call as spans in one trace per run, with tokens, cost and outcome, so any agent run can be replayed and explained."
layers: [service]
permalink: /agentic/agent-observability/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When a normal service misbehaves, you read logs and traces. When an agent misbehaves, the question is "why did it decide to do that?", and the answer is in its **trajectory**: what it saw, what it called, what came back, at every step. Without a record of that, agent bugs are unreproducible stories.

Agent observability uses the same tools as the rest of your stack: **OpenTelemetry** traces with one trace per agent run, a span per model call and per tool call, and attributes for model, tokens, cache hits, cost, stop reason and errors. Add the transcript (stored with care, as it may contain personal data) and dashboards for success rate, cost per task and tool error rates.

**Words you'll meet below**

**Words you'll meet below**

- **Trace per run**: all steps of one agent run under one trace ID.
- **LLM span**: one model call, with model, token and cost attributes.
- **Tool span**: one tool execution, with its arguments, result size and error status.
- **Transcript**: the full conversation of a run, stored for debugging.
- **Cost attribution**: tagging spend by feature, tenant and user.
- **GenAI semantic conventions**: OpenTelemetry's standard attribute names for model calls.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Early LLM apps logged prompts as strings in application logs. As agents grew to dozens of steps, teams moved to structured tracing so that a run can be viewed as a tree, filtered by cost or failure, and compared across versions.

**In this track.** General observability practice is the ({{ site.baseurl }}/obs/opentelemetry/) and ({{ site.baseurl }}/obs/distributed-tracing/) pages; earlier coverage of LLM monitoring is ({{ site.baseurl }}/ai/llm-observability/); evaluations that use these traces are ({{ site.baseurl }}/agentic/agent-evals/).

**Where it shows up.** Production agents of every kind, cost reviews, incident analysis and eval runs.

</details>

## The idea

- **One trace per run, one span per step**: model calls and tool calls nested under the run.
- **Record tokens, cache reads, model, effort and stop reason** on every model span.
- **Record tool name, duration, result size and error** on every tool span; redact sensitive arguments.
- **Compute cost per run** and attribute it to feature, tenant and user.
- **Alert on agent-specific signals**: runs hitting turn limits, tool error spikes, cost per task jumping, refusals.
- **Store transcripts with retention and access controls**; they may contain personal data.

## In code

```java
String runAgent(String task) {
    Span run = tracer.spanBuilder("agent.run").setAttribute("agent.name", "support-triage").startSpan();
    try (Scope s = run.makeCurrent()) {
        for (int turn = 0; turn < MAX_TURNS; turn++) {
            Span call = tracer.spanBuilder("llm.call").startSpan();
            Message r = client.messages().create(nextParams());
            call.setAttribute("gen_ai.request.model", "claude-opus-5-5");
            call.setAttribute("gen_ai.usage.input_tokens", r.usage().inputTokens());
            call.setAttribute("gen_ai.usage.output_tokens", r.usage().outputTokens());
            call.setAttribute("llm.cache_read_tokens", r.usage().cacheReadInputTokens().orElse(0L));
            call.setAttribute("llm.stop_reason", r.stopReason().map(Object::toString).orElse("none"));
            call.end();
            // ... tool spans around each tool execution, same pattern
            if (done(r)) return answer(r);
        }
        run.setAttribute("agent.outcome", "turn_limit");
        throw new AgentLimitExceeded();
    } finally { run.end(); }
}
```

## Pitfalls & production gotchas

- **Prompts and results in free-text logs**, impossible to query and full of personal data.
- **No cost attribution**, so a runaway feature or tenant is invisible.
- **Sampling away agent traces** so the failed runs you need are gone.
- **Transcripts kept forever** without access control.
- **Dashboards of request counts only**, missing success rate and cost per task.

## Interview angle

> **How do you trace an agent run?** One trace per run, with spans for each model call and tool call carrying tokens, cost, stop reasons and errors.
>
> **Which metrics matter for agents?** Task success rate, cost per task, turns per task, tool error rate, limit hits and refusals.
>
> **What is sensitive about agent transcripts?** They can contain personal data and secrets, so they need redaction, access control and retention limits.

## My notes

<p class="empty">Nothing here yet.</p>
