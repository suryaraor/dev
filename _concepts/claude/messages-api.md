---
layout: concept
track: claude
n: 2
slug: messages-api
title: "The Messages API from Java"
gist: "One endpoint, POST /v1/messages: a system prompt, a list of user and assistant turns, optional tools, and a response made of content blocks."
layers: [service, client]
permalink: /claude/messages-api/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Everything you do with Claude goes through one endpoint, **`POST /v1/messages`**. You send a model ID, a `max_tokens` limit, an optional **system prompt**, and a list of **messages** that alternate between `user` and `assistant`. Claude answers with a list of **content blocks**: text, thinking, tool calls and so on, plus a **stop reason** saying why it stopped.

The API is stateless: it remembers nothing between calls. A "conversation" is just your code sending the whole history again each time. The official Java SDK (`com.anthropic:anthropic-java`) wraps this in typed builders, retries, timeouts and streaming, so you rarely touch raw JSON.

**Words you'll meet below**

**Words you'll meet below**

- **System prompt**: operator instructions that frame the whole conversation.
- **Messages**: the alternating `user` / `assistant` turns you send each time.
- **Content block**: one typed piece of a message: `text`, `thinking`, `tool_use`, `tool_result`, `image`, `document`.
- **Stop reason**: why the response ended: `end_turn`, `max_tokens`, `tool_use`, `pause_turn`, `refusal`.
- **max_tokens**: a hard ceiling on output length for one response.
- **Streaming**: receiving the response as server-sent events while it is generated.
- **Usage**: the input, output and cache token counts returned with every response.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Older chat APIs returned one string. Claude returns typed blocks because a single answer can mix reasoning, text, tool calls and citations; your code must handle each kind on purpose rather than concatenating everything.

**In this track.** The loop that handles `tool_use` blocks is ({{ site.baseurl }}/agentic/agent-loop/); thinking blocks are ({{ site.baseurl }}/claude/thinking-effort/); caching the stable prefix is ({{ site.baseurl }}/claude/prompt-caching/). Framework-level wrappers are covered in ({{ site.baseurl }}/ai/spring-ai/) and ({{ site.baseurl }}/ai/langchain4j/).

**Where it shows up.** Any Java service calling Claude directly, and underneath every framework that calls it for you.

</details>

## The idea

- **Stateless request, full history each time**: your service owns the conversation and decides what to send.
- **Read the stop reason before the content**: `max_tokens` means truncated, `tool_use` means run tools and continue, `refusal` means do not treat the content as an answer.
- **Iterate content blocks by type**; never assume block zero is the text.
- **Stream anything long** so you do not hit HTTP timeouts, and so users see progress.
- **Let the SDK retry**: it already retries rate limits and transient errors with backoff; wrapping it in your own retry loop multiplies attempts.
- **Catch typed exceptions** (`RateLimitException`, `NotFoundException`, `AnthropicServiceException`) rather than string-matching messages.
- **Log `usage`** on every call: it is your cost and cache-hit telemetry.

## In code

```java
AnthropicClient client = AnthropicOkHttpClient.fromEnv();   // reads ANTHROPIC_API_KEY

MessageCreateParams params = MessageCreateParams.builder()
    .model("claude-opus-5-5")
    .maxTokens(16000L)
    .system("You are a concise assistant for a Java team. Answer in plain English.")
    .addUserMessage("When should I use a record instead of a Lombok @Value class?")
    .build();

Message response = client.messages().create(params);

if (response.stopReason().map(r -> r.equals(StopReason.MAX_TOKENS)).orElse(false)) {
    log.warn("answer was cut off; raise max_tokens or ask for less");
}
response.content().forEach(block ->
    block.text().ifPresent(t -> System.out.println(t.text())));
log.info("tokens in={} out={}", response.usage().inputTokens(), response.usage().outputTokens());
```

```java
// streaming: print text as it arrives
try (StreamResponse<RawMessageStreamEvent> stream = client.messages().createStreaming(params)) {
    stream.stream()
        .flatMap(e -> e.contentBlockDelta().stream())
        .flatMap(d -> d.delta().text().stream())
        .forEach(t -> System.out.print(t.text()));
}
```

## Pitfalls & production gotchas

- **Ignoring `stop_reason`** and showing users a truncated or refused answer as if it were complete.
- **Low `max_tokens`** that silently cuts long answers mid-sentence.
- **One shared mutable history list** across requests or users, leaking one user's turns into another's.
- **Non-streaming requests with huge outputs** that hit the client timeout and retry, paying twice.
- **Raw string matching on tool input JSON**; always parse it.

## Interview angle

> **Is the Messages API stateful?** No. Each request carries the full conversation; the client keeps the history and decides what to resend.
>
> **What is a content block and why does it matter?** A typed piece of the response (text, thinking, tool use, and so on); code must branch on type, because one response can contain several kinds.
>
> **What do you check before using a response?** The stop reason: truncated, tool use, refusal and normal completion each need different handling.

## My notes

<p class="empty">Nothing here yet.</p>
