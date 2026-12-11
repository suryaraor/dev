---
layout: concept
track: ai
n: 20
slug: local-models
title: "Choosing Models: Hosted, Open-Weight & Local"
gist: "Pick models per task by quality, latency, cost, privacy and operations; run open-weight models locally with Ollama for development or data that can't leave."
layers: [service, container]
permalink: /ai/local-models/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Which model?" is a recurring decision. **Hosted frontier models** (Claude, GPT, Gemini) offer the best quality and zero infrastructure, billed per token. **Open-weight models** (Llama, Mistral, Qwen, Gemma and others) can run on your own hardware or a private cloud, which helps with data residency, offline use and predictable cost at high volume, at the price of operating GPUs and usually lower quality for hard tasks.

For development, **Ollama** makes running small open models locally trivial, and Spring AI or LangChain4j talk to it like any other provider. In production, many systems mix models: a small, cheap model for classification and routing, a frontier model for complex reasoning, and possibly a local model for sensitive data.

**Words you'll meet below**

- **Frontier model**: the most capable hosted models.
- **Open-weight model**: weights published for self-hosting.
- **Quantisation**: reducing weight precision to run models on smaller hardware.
- **Ollama**: a tool to run open models locally with a simple API.
- **vLLM**: a high-throughput server for self-hosted models.
- **Model routing**: sending each request to the most suitable model.
- **Data residency**: keeping data within a region or on-premises.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Open-weight models have improved quickly, and techniques like [quantization](https://suryarao.in/msds/adl/quantization/) and [LoRA](https://suryarao.in/msds/adl/lora/) fine-tuning make them practical on modest hardware. Hosted providers also offer regional and private deployment options (for example through cloud platforms like Bedrock, Vertex AI and Azure).

**In this track.** Model choice drives [cost]({{ site.baseurl }}/ai/tokens-context/), quality (measured by [evals]({{ site.baseurl }}/ai/evals/)) and [security]({{ site.baseurl }}/ai/llm-security/) posture; [Spring AI]({{ site.baseurl }}/ai/spring-ai/) and [LangChain4j]({{ site.baseurl }}/ai/langchain4j/) make switching a configuration change. Running GPUs on Kubernetes relates to [the ops track]({{ site.baseurl }}/ops/platform-choices/).

**Where it shows up.** Architecture decisions, procurement and privacy reviews, local development setups, and cost optimisation projects.

</details>

## The idea

| Option | Strengths | Costs and limits | Typical use |
|---|---|---|---|
| Hosted frontier model | Best quality, no infra, fast to start | Per-token cost, data leaves your network (under agreements) | Complex reasoning, writing, agents |
| Hosted small model | Fast, cheap | Weaker on hard tasks | Classification, extraction, routing |
| Cloud-hosted via your cloud account | Regional control, enterprise agreements | Some features lag direct APIs | Regulated environments |
| Self-hosted open-weight | Data stays in, predictable cost at scale | GPUs, ops, lower quality on hard tasks | Sensitive data, offline, very high volume |
| Local (Ollama) | Free, private, offline | Small models only | Development, demos, tests |

Choosing:

- **Decide per task with evals**, not by leaderboard.
- **Abstract the provider** behind Spring AI or LangChain4j and configuration.
- **Route**: cheap model first, escalate to a stronger one when needed.
- **Re-evaluate regularly**; the landscape changes every few months.

## In code

```bash
ollama pull llama3.2:3b           # a small open model for local development
ollama serve                      # API on localhost:11434
```

```yaml
# application-local.yaml: use Ollama locally, hosted model in other profiles
spring:
  ai:
    model:
      chat: ollama
    ollama:
      base-url: http://localhost:11434
      chat:
        options:
          model: llama3.2:3b
          temperature: 0.2
---
# application-prod.yaml
spring:
  ai:
    model:
      chat: anthropic
    anthropic:
      chat:
        options:
          model: claude-sonnet-5-5
```

```java
// route by task: small model for triage, larger for drafting replies
@Bean ChatClient triageClient(AnthropicChatModel model) {
    return ChatClient.builder(model)
        .defaultOptions(AnthropicChatOptions.builder().model("claude-haiku-5-5").maxTokens(200).build())
        .build();
}
```

## Pitfalls & production gotchas

- **Choosing by hype or benchmarks** instead of your own evals.
- **Self-hosting for cost** without counting GPU and operations costs.
- **Local-only testing** with a small model, then surprises with the production model (or the reverse).
- **Hard-coded model names** scattered across the code.
- **Ignoring data processing terms** of hosted providers.

## Interview angle

> **How do you choose an LLM for a feature?** Evaluate candidates on your own task data for quality, then weigh latency, cost, privacy and operational effort.
>
> **When would you self-host an open-weight model?** For strict data residency or offline needs, very high volume with predictable cost, or specialised fine-tuned models, accepting GPU operations.
>
> **Why route between models?** To use cheap, fast models for simple steps and reserve expensive ones for complex reasoning.

## My notes

<p class="empty">Nothing here yet.</p>
