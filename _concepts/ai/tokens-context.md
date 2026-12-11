---
layout: concept
track: ai
n: 2
slug: tokens-context
title: "Tokens, Context Windows & Cost"
gist: "Everything is billed and limited in tokens; manage what goes into the context, choose models by task, and cache what repeats."
layers: [service]
permalink: /ai/tokens-context/
---

<div class="intro" markdown="1">

**New to this? Start here.**

LLM APIs charge per **token**, separately for input and output, and every model has a **context window** limiting how many tokens one call can include. A chat with long history, a retrieved document set, tool definitions and a system prompt can easily reach tens of thousands of input tokens per request, and output tokens are typically several times more expensive than input.

Managing tokens is therefore part of the design: what goes into the context (and what doesn't), which model handles which step, how long answers may be, and what can be **cached**. Bigger context windows help, but stuffing them full is slow, expensive, and can make the model *worse* at finding what matters.

**Words you'll meet below**

- **Input / output tokens**: what you send / what the model generates; priced differently.
- **Context window**: the limit for input plus output in one call.
- **`max_tokens`**: the cap on generated output.
- **Prompt caching**: reusing processed prompt prefixes across calls at reduced cost and latency.
- **Tokenizer**: the model-specific splitting of text into tokens.
- **Model tiers**: large, capable models vs small, fast, cheap ones.
- **Batch API**: discounted asynchronous processing for non-urgent jobs.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Context windows grew from a few thousand tokens to hundreds of thousands and more; prices per token fell sharply while capability rose. [Tokenization](https://suryarao.in/msds/nlp/tokenization/) and the [KV cache](https://suryarao.in/msds/adl/kv-cache/) explain why long contexts cost what they do.

**In this track.** Token budgets shape [chat memory]({{ site.baseurl }}/ai/chat-memory/), [RAG]({{ site.baseurl }}/ai/rag/) retrieval sizes and [prompts]({{ site.baseurl }}/ai/prompt-engineering/); costs are tracked in [LLM observability]({{ site.baseurl }}/ai/llm-observability/). Smaller or [local models]({{ site.baseurl }}/ai/local-models/) are one cost lever.

**Where it shows up.** Monthly AI bills, "context length exceeded" errors, slow responses with long prompts, and architecture decisions about which model does what.

</details>

## The idea

- **Measure tokens** per request type (the API returns usage); know your cost per conversation or document.
- **Trim context**: summarise old chat turns, retrieve fewer but better chunks, send only relevant tool definitions.
- **Right-size models**: a small model for classification, routing and extraction; a large one for complex reasoning and writing.
- **Cache stable prefixes** (system prompt, tool definitions, reference documents) with prompt caching.
- **Cap output** with `max_tokens` and instructions about length.
- **Batch** offline workloads (nightly summarisation) at discounted rates.
- **Set budgets and alerts** per tenant or feature.

## In code

```java
// read usage from every response and record it as metrics
ChatResponse resp = chatClient.prompt().user(question).call().chatResponse();
Usage usage = resp.getMetadata().getUsage();
registry.counter("llm.tokens", "direction", "input", "feature", "support").increment(usage.getPromptTokens());
registry.counter("llm.tokens", "direction", "output", "feature", "support").increment(usage.getCompletionTokens());
```

```text
Rough monthly cost sketch (illustrative prices; check your provider's current price list)
  50,000 support conversations x 6 turns
  per turn: 3,000 input tokens (system + history + 3 chunks), 250 output tokens
  input  = 50,000 x 6 x 3,000 = 900M tokens
  output = 50,000 x 6 x   250 =  75M tokens
  -> input dominates: caching the 1,500-token system prompt and trimming history cut it by about half
```

## Pitfalls & production gotchas

- **Full chat history on every turn**, growing cost quadratically with conversation length.
- **Dumping whole documents** into the context instead of retrieving relevant parts.
- **One large model for everything**.
- **No usage tracking**, so the bill is the first signal.
- **Truncated output** because `max_tokens` was too low for structured responses.

## Interview angle

> **What drives LLM cost in an application?** Input and output tokens per call times call volume; long histories, large retrieved context and verbose outputs are the usual culprits.
>
> **How do you reduce token usage?** Trim or summarise history, retrieve less but better context, use smaller models where possible, cache stable prefixes, and cap outputs.
>
> **Is a bigger context window always better?** No; it costs more, is slower, and irrelevant content can distract the model.

## My notes

<p class="empty">Nothing here yet.</p>
