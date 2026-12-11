---
layout: concept
track: ai
n: 1
slug: llm-basics
title: "How LLMs Work (for Application Developers)"
gist: "A large language model predicts the next token given the text so far; everything you build on it follows from that one fact."
layers: [service]
permalink: /ai/llm-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **large language model** (LLM) is a neural network trained on huge amounts of text to predict the next **token** (a word piece) given everything before it. Generate one token, append it, predict again: that loop produces answers, code, summaries and JSON. Instruction tuning and preference training then teach the model to follow instructions and respond helpfully.

For an application developer, a few consequences matter more than the maths. The model only knows what was in its training data plus what you put in the **prompt**. It has no memory between calls unless you send the history again. It can be confidently wrong (**hallucinate**). Its output is probabilistic, so the same prompt can give different answers. And you pay per token, in and out.

**Words you'll meet below**

- **Token**: the unit models read and write, roughly three-quarters of an English word.
- **Context window**: the maximum tokens a model can consider at once (prompt plus output).
- **Inference**: running the model to generate output.
- **Temperature**: how random sampling is; lower is more deterministic.
- **System prompt**: instructions that frame the model's behaviour for a conversation.
- **Hallucination**: fluent output that isn't true or isn't supported by the input.
- **Foundation model**: a large pretrained model used for many tasks (Claude, GPT, Gemini, Llama, Mistral).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** LLMs are built on the [transformer](https://suryarao.in/msds/nlp/transformer/) architecture with [attention](https://suryarao.in/msds/nlp/attention/), trained on next-token prediction and then aligned with [instruction tuning and RLHF](https://suryarao.in/msds/nlp/instruction-tuning-rlhf/). The MSDS notes cover the internals; this track is about using them well from Java.

**In this track.** Next come [tokens, context and cost]({{ site.baseurl }}/ai/tokens-context/), the Java libraries ([Spring AI]({{ site.baseurl }}/ai/spring-ai/), [LangChain4j]({{ site.baseurl }}/ai/langchain4j/)), [prompting]({{ site.baseurl }}/ai/prompt-engineering/), and then the building blocks of real applications: [structured output]({{ site.baseurl }}/ai/structured-output/), [tool calling]({{ site.baseurl }}/ai/tool-calling/) and [RAG]({{ site.baseurl }}/ai/rag/).

**Where it shows up.** Support assistants, document Q&A, data extraction from emails and PDFs, code review helpers, classification and routing, and agents that act on your APIs.

</details>

## The idea

What the model gives you, and what it doesn't:

- **It's a function from text to text** (plus images or other inputs for multimodal models); your application wraps it with data, tools, validation and UX.
- **Stateless**: each API call is independent; conversation memory is something you send.
- **Knowledge has a cutoff**; current or private information must be supplied (RAG, tools).
- **Non-deterministic**: design for variation; validate outputs; test with evaluation sets, not single examples.
- **Instructions are strong but not guarantees**: the model usually follows them, so put hard rules in code.
- **Choose the model per task**: large models for complex reasoning, small fast ones for classification and extraction.

## In code

```java
// the essence of every LLM call: messages in, message out
var response = anthropic.messages().create(MessageCreateParams.builder()
    .model("claude-sonnet-5-5")
    .maxTokens(500)
    .system("You are a support assistant for Acme Tea. Answer briefly. If unsure, say so.")
    .addUserMessage("Can I return an opened tin of oolong?")
    .build());
String answer = response.content().get(0).text().orElseThrow().text();
```

```text
What actually happens
  "Can I return an opened tin of oolong?"
     -> tokens: [Can][ I][ return][ an][ opened][ tin][ of][ ool][ong][?]
     -> model predicts next token, appends, repeats ... until a stop condition
  The model has never seen Acme's return policy: without it in the prompt, it will guess.
```

## Pitfalls & production gotchas

- **Treating output as facts** without grounding or verification.
- **Expecting memory** across calls.
- **Putting business rules only in the prompt** (discount limits, permissions) instead of code.
- **Testing with three examples** and shipping.
- **Ignoring latency and cost** of large models for simple tasks.

## Interview angle

> **How does an LLM generate text?** It repeatedly predicts the next token from the context so far, samples one, appends it, and continues until a stop condition.
>
> **Why do LLMs hallucinate?** They generate plausible continuations, not verified facts; without grounding data they fill gaps with likely-sounding text.
>
> **What does an application add around the model?** Context (data, history), tools, output validation, guardrails, evaluation and a user experience.

## My notes

<p class="empty">Nothing here yet.</p>
