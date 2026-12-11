---
layout: concept
track: ai
n: 19
slug: llm-observability
title: "Observing LLM Features in Production"
gist: "Trace each model call with prompts, tokens, latency, cost and tool calls; monitor quality signals; and keep sensitive content under control."
layers: [service, container]
permalink: /ai/llm-observability/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An LLM feature can fail in ways your normal dashboards don't show: answers getting worse after a provider update, costs doubling because a prompt grew, latency spikes from a slow model region, an agent looping through tools, or retrieval quietly returning stale documents. You need observability specific to LLM calls.

Spring AI and LangChain4j emit **observations** for model calls (model name, token usage, latency, finish reason) as Micrometer metrics and OpenTelemetry spans, following emerging **GenAI semantic conventions**. Add the prompt and response content where appropriate (sampled, scrubbed), tool calls and retrieval results as child spans, and **quality signals** like user feedback and escalation rates.

**Words you'll meet below**

- **GenAI semantic conventions**: OpenTelemetry attribute names for model calls (`gen_ai.request.model`, `gen_ai.usage.input_tokens`).
- **Token usage metrics**: input and output tokens per model and feature.
- **Finish reason**: why generation stopped (end, max tokens, tool call).
- **Prompt and completion logging**: recording content for debugging, with care.
- **Feedback signals**: thumbs, edits, escalations, task success.
- **LLM ops platforms**: tools for tracing, datasets and evals (Langfuse, LangSmith, Arize, vendor APM).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** LLM observability grew from general APM plus dedicated tracing tools. OpenTelemetry's GenAI conventions are converging the field so the same traces work across backends.

**In this track.** It extends the observability track ([OpenTelemetry]({{ site.baseurl }}/obs/opentelemetry/), [Micrometer]({{ site.baseurl }}/obs/micrometer/), [costs and governance]({{ site.baseurl }}/obs/telemetry-costs/)) to AI features, feeds [evals]({{ site.baseurl }}/ai/evals/) with real cases, and tracks [token costs]({{ site.baseurl }}/ai/tokens-context/).

**Where it shows up.** AI feature dashboards, cost alerts, debugging "why did it say that?", and sourcing new eval cases from production failures.

</details>

## The idea

- **Metrics**: requests, latency (time to first token and total), tokens in/out, cost, errors and finish reasons, by feature and model.
- **Traces**: one span per model call, child spans for retrieval and tool calls, linked to the user request.
- **Content capture**: off or sampled by default; scrub personal data; restricted access; short retention.
- **Quality**: feedback rates, escalations to humans, "I don't know" rates, judge scores on sampled traffic.
- **Alerts**: cost per hour above budget, error rate, latency, sudden changes in output length or refusal rate.
- **Feed failures into the eval set**.

## In code

```properties
# Spring AI observations (Micrometer metrics + spans)
management.observations.key-values.app=support-assistant
spring.ai.chat.observations.log-prompt=false          # content capture off by default in prod
spring.ai.chat.observations.log-completion=false
spring.ai.chat.client.observations.log-prompt=false
management.tracing.sampling.probability=0.2
```

```text
Trace: POST /api/assistant  3.1 s
├─ chat_client  support-assistant                         3.1 s
│  ├─ vector_store query  topK=4  filter=tenant           120 ms
│  ├─ chat claude-sonnet-5-5   in=2,940 out=212 finish=tool_calls   1.1 s
│  ├─ tool getOrderStatus(orderId=981)                     45 ms
│  └─ chat claude-sonnet-5-5   in=3,210 out=160 finish=stop        1.6 s

PromQL: token cost per hour by feature (prices as recording-rule constants)
sum by (feature) (rate(gen_ai_client_token_usage_total{token_type="input"}[1h])) * 3600 * on() group_left input_price_per_token
```

## Pitfalls & production gotchas

- **Logging full prompts and completions** with personal data everywhere.
- **No per-feature attribution** of tokens and cost.
- **Ignoring finish reasons** (silent truncation).
- **Only technical metrics**, missing quality regressions.
- **No link from user feedback to traces**, so bad answers can't be investigated.

## Interview angle

> **What would you monitor for an LLM feature?** Latency (including time to first token), token usage and cost, errors and finish reasons, tool and retrieval behaviour, and quality signals like feedback and escalations.
>
> **Should you log prompts and responses?** Selectively: sampled, scrubbed, access-controlled and short-lived, because they often contain personal data.
>
> **How does production observability improve the model feature?** Failures and bad answers found in traces become new eval cases, guiding prompt and retrieval changes.

## My notes

<p class="empty">Nothing here yet.</p>
