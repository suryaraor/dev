---
layout: concept
track: ai
n: 8
slug: streaming
title: "Streaming Responses to the Browser"
gist: "Stream tokens as they're generated with Flux and Server-Sent Events, so users see answers start in under a second instead of waiting for the whole response."
layers: [service, controller, client]
permalink: /ai/streaming/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A long answer can take ten seconds or more to generate. Waiting for the whole thing feels broken; seeing words appear immediately feels fast, even if the total time is the same. **Streaming** sends tokens to the client as the model produces them.

LLM APIs stream over HTTP using Server-Sent Events. Spring AI exposes this as a reactive **`Flux<String>`** via `.stream()`, which a Spring MVC or WebFlux controller can forward as **SSE** to the browser. The frontend reads the stream and appends text as it arrives. The details that matter: time to first token, cancellation when the user leaves, and handling errors mid-stream.

**Words you'll meet below**

- **Streaming**: delivering output incrementally as it's generated.
- **Time to first token (TTFT)**: latency until the first token arrives.
- **SSE (Server-Sent Events)**: a one-way HTTP streaming format (`text/event-stream`).
- **`Flux`**: Project Reactor's asynchronous stream type.
- **Backpressure / cancellation**: flow control / stopping generation when the client disconnects.
- **Chunk**: a piece of streamed output (one or more tokens).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Streaming became the default UX for chat interfaces. SSE is simpler than WebSockets for one-way streams and works through most proxies; the API track covers [real-time options]({{ site.baseurl }}/api/realtime/).

**In this track.** Streaming is supported by [Spring AI]({{ site.baseurl }}/ai/spring-ai/) and [LangChain4j]({{ site.baseurl }}/ai/langchain4j/); [tool calling]({{ site.baseurl }}/ai/tool-calling/) and [structured output]({{ site.baseurl }}/ai/structured-output/) need care when streaming. Reactive concepts are in the concurrency track ([reactive]({{ site.baseurl }}/conc/reactive/)); the frontend side uses the web track's [API calls]({{ site.baseurl }}/web/api-calls/).

**Where it shows up.** Chat UIs, live summarisation, code generation panels, and proxy configurations that accidentally buffer streams.

</details>

## The idea

- **Stream user-facing text**; use non-streaming calls for structured output your code parses.
- **SSE endpoint** producing `text/event-stream`; works with Spring MVC (returning `Flux`) or WebFlux.
- **Cancel upstream** when the client disconnects, to stop paying for tokens nobody reads.
- **Disable buffering** in proxies (nginx `X-Accel-Buffering: no`, ingress settings).
- **Signal errors** as a final event; the UI shows a retry option.
- **Collect the full text** server-side at the end if you need to store or evaluate it.

## In code

```java
@RestController
class StreamingChatController {
    private final ChatClient assistant;

    @GetMapping(path = "/api/assistant/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    Flux<ServerSentEvent<String>> stream(@RequestParam String q) {
        return assistant.prompt().user(q).stream().content()
            .map(chunk -> ServerSentEvent.builder(chunk).build())
            .concatWith(Flux.just(ServerSentEvent.<String>builder().event("done").data("").build()))
            .onErrorResume(e -> Flux.just(ServerSentEvent.<String>builder().event("error").data("generation failed").build()));
        // client disconnect cancels the Flux, which cancels the upstream model request
    }
}
```

```typescript
// browser: append chunks as they arrive
const answer = ref('');
const es = new EventSource(`/api/assistant/stream?q=${encodeURIComponent(question)}`);
es.onmessage = e => { answer.value += e.data; };
es.addEventListener('done', () => es.close());
es.addEventListener('error', () => { es.close(); showRetry(); });
```

## Pitfalls & production gotchas

- **Proxies buffering** the whole response, defeating streaming.
- **No cancellation**, so abandoned requests keep generating (and costing).
- **Parsing JSON from a partial stream**.
- **Long-running connections** hitting ingress or load balancer idle timeouts.
- **`EventSource` only supports GET**; for POST bodies use `fetch` with a readable stream.

## Interview angle

> **Why stream LLM responses?** To cut perceived latency: users see output after the first token instead of waiting for the full generation.
>
> **How do you stream from Spring to the browser?** Return a `Flux` as Server-Sent Events (`text/event-stream`) and consume it with EventSource or fetch streaming.
>
> **What happens if the user closes the page mid-stream?** The server should detect the disconnect and cancel the upstream model call to stop generating tokens.

## My notes

<p class="empty">Nothing here yet.</p>
