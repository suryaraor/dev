---
layout: concept
track: claude
n: 4
slug: prompt-caching
title: "Prompt Caching"
gist: "Reuse the processed prefix of a request (tools, system prompt, documents, history) for a fraction of the input price and much lower latency."
layers: [service]
permalink: /claude/prompt-caching/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Agents and chat apps resend the same large prefix on every call: tool definitions, a long system prompt, reference documents, the conversation so far. **Prompt caching** lets Claude reuse the work it already did on that prefix. Cached tokens are read at about a tenth of the normal input price and come back faster.

The rule that governs everything is **prefix matching**. The request is rendered in order: tools, then system, then messages. If any byte changes, everything after it misses the cache. So stable content goes first and volatile content (timestamps, user questions, request IDs) goes last.

**Words you'll meet below**

**Words you'll meet below**

- **Cache breakpoint**: a `cache_control` marker saying "cache everything up to here".
- **Prefix**: the part of the request before the breakpoint, which must be byte-identical to hit.
- **Cache write / read**: the first request pays a small premium to write; later ones read cheaply.
- **TTL**: how long the cache lives: 5 minutes by default, 1 hour as an option.
- **Silent invalidator**: something that changes the prefix every call without you noticing.
- **cache_read_input_tokens**: the usage field that proves you are hitting the cache.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** In agent loops, input tokens dwarf output tokens: each turn resends the growing history. Caching is the single biggest free cost and latency win, which is why every serious agent harness is designed around a stable prefix.

**In this track.** Caching shapes ({{ site.baseurl }}/agentic/context-engineering/), explains why tool search appends rather than swaps tools ({{ site.baseurl }}/claude/tool-search/), and is the first lever in ({{ site.baseurl }}/agentic/agent-cost/).

**Where it shows up.** RAG over a fixed policy document, chat with a long system prompt, coding agents with dozens of tools, and any multi-turn loop.

</details>

## The idea

- **Order for stability**: tool list (sorted, deterministic), then frozen system prompt, then documents, then history, then the new question.
- **Put a breakpoint after the stable part**, and let automatic caching move the tail breakpoint forward as the conversation grows.
- **Hunt silent invalidators**: `LocalDateTime.now()` in the system prompt, unsorted JSON, a tool list built from a `HashMap`, per-user IDs near the top.
- **Changing tools or models mid-session invalidates everything**; append instructions as mid-conversation system messages instead of editing the system prompt.
- **Verify with usage numbers**: if `cache_read_input_tokens` stays zero across repeated calls, something in the prefix is changing.
- **Short prefixes do not cache**; there is a model-dependent minimum size.

## In code

```java
MessageCreateParams params = MessageCreateParams.builder()
    .model("claude-opus-5-5")
    .maxTokens(4000L)
    .systemOfTextBlockParams(List.of(
        TextBlockParam.builder()
            .text(policyHandbook)                            // 40 pages, identical on every call
            .cacheControl(CacheControlEphemeral.builder()
                .ttl(CacheControlEphemeral.Ttl.TTL_1H).build())
            .build()))
    .addUserMessage(customerQuestion)                        // varies: after the breakpoint
    .build();

Message r = client.messages().create(params);
log.info("cache write={} read={} uncached={}",
    r.usage().cacheCreationInputTokens().orElse(0L),
    r.usage().cacheReadInputTokens().orElse(0L),
    r.usage().inputTokens());
```

## Pitfalls & production gotchas

- **A timestamp or request ID in the system prompt**, so every request writes a new cache and none reads.
- **Tool definitions generated in nondeterministic order.**
- **Switching model or effort mid-conversation** for a "cheap turn", losing the whole cached prefix.
- **Assuming caching works** without checking the usage fields in logs and dashboards.
- **Five-minute TTL on traffic that arrives every ten minutes**; use the one-hour TTL or accept misses.

## Interview angle

> **How does prompt caching decide a hit?** By exact prefix match over tools, system and messages up to a breakpoint; any byte change before it is a miss.
>
> **Why is caching especially important for agents?** Each turn resends the whole growing history, so input tokens dominate cost; caching makes the repeated prefix cheap and fast.
>
> **Name two silent cache invalidators.** A timestamp in the system prompt and a tool list serialised in nondeterministic order.

## My notes

<p class="empty">Nothing here yet.</p>
