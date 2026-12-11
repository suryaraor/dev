---
layout: concept
track: ai
n: 5
slug: prompt-engineering
title: "Prompt Engineering for Developers"
gist: "Clear instructions, relevant context, examples and an explicit output format; prompts are code, so version, test and review them."
layers: [service]
permalink: /ai/prompt-engineering/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The prompt is the program you give the model. Small changes in wording, ordering or examples can change results a lot, and vague prompts get vague results. Good prompting isn't magic phrases; it's clear communication: what the task is, who the audience is, what context to use, what format to return, and what to do when unsure.

For developers, prompts are also **code**: they live in the repository, have versions, get reviewed, and are tested against an evaluation set before changes ship. Treating them as throwaway strings is how a "small wording tweak" silently breaks a feature.

**Words you'll meet below**

- **System prompt**: role, rules and style for the whole interaction.
- **Few-shot examples**: sample inputs and outputs showing what you want.
- **Delimiters / tags**: marking sections like `<document>` and `<question>`.
- **Chain of thought / extended thinking**: letting the model reason before answering.
- **Prompt template**: a prompt with placeholders filled at runtime.
- **Prefill / output format**: steering the response shape.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** [In-context learning](https://suryarao.in/msds/nlp/in-context-learning/) is why examples in the prompt work. Model providers publish prompting guides; techniques shift as models improve (modern models need less trickery and more clarity). Automated prompt optimisation and evaluation tools are emerging.

**In this track.** Prompts feed [Spring AI]({{ site.baseurl }}/ai/spring-ai/) and [LangChain4j]({{ site.baseurl }}/ai/langchain4j/), shape [structured output]({{ site.baseurl }}/ai/structured-output/), are verified by [evaluations]({{ site.baseurl }}/ai/evals/), and must resist [prompt injection]({{ site.baseurl }}/ai/llm-security/).

**Where it shows up.** `prompts/` folders with templates, A/B tests of prompt versions, regressions after model upgrades, and debates about "the AI isn't following instructions".

</details>

## The idea

- **Be explicit**: the task, constraints, audience, length and what to do when information is missing ("say you don't know").
- **Separate instructions from data** with clear delimiters, and put long documents before the question.
- **Give examples** of tricky cases (two to five good ones beat a page of rules).
- **Specify output format** precisely; use structured output features for machine-read results.
- **Let it reason** for complex tasks (ask it to think step by step, or enable extended thinking), and keep the reasoning out of the final user-visible answer if needed.
- **Keep prompts in files**, versioned, with an evaluation set run on every change.
- **Re-evaluate on model upgrades**.

## In code

```text
# src/main/resources/prompts/refund-decision.st  (Spring AI StringTemplate, {placeholders})
You review refund requests for Acme Tea against the policy below.

<policy>
{policy}
</policy>

<request>
{request}
</request>

Rules:
- Decide only from the policy. If the policy does not cover the case, answer NEEDS_HUMAN.
- Never promise amounts; the system calculates refunds.

Examples:
<example>request: "Tin arrived dented, unopened, 5 days ago" -> APPROVE (damaged on arrival, within 30 days)</example>
<example>request: "Opened, didn't like the taste, 50 days ago" -> REJECT (outside 30 days)</example>

Respond with the decision and a one-sentence reason citing the policy section.
```

```java
@Value("classpath:prompts/refund-decision.st") Resource refundPrompt;

RefundDecision decide(String request) {
    return chat.prompt()
        .user(u -> u.text(refundPrompt).param("policy", policy.text()).param("request", request))
        .call()
        .entity(RefundDecision.class);
}
```

## Pitfalls & production gotchas

- **Prompts scattered as string literals**, unreviewed and untested.
- **Contradictory rules** accumulated over time.
- **User input mixed into instructions** without delimiters (injection risk).
- **"Fixing" one failure** by adding a rule that breaks five other cases, unnoticed without evals.
- **Over-long prompts** full of capital-letter warnings instead of clear structure.

## Interview angle

> **What makes a good prompt?** Clear task and constraints, relevant context separated from instructions, a few representative examples, and an explicit output format.
>
> **How do you manage prompts in production code?** As versioned files, reviewed like code, with an evaluation set run on every change and on model upgrades.
>
> **What are few-shot examples?** Sample input-output pairs in the prompt that show the model the expected behaviour and format.

## My notes

<p class="empty">Nothing here yet.</p>
