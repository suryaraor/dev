---
layout: concept
track: api
n: 19
slug: realtime
title: "Real-Time APIs: Polling, SSE & WebSockets"
gist: "Push updates to clients with server-sent events for one-way streams or WebSockets for two-way, and know when plain polling is enough."
layers: [client, controller]
permalink: /api/realtime/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some screens need live data: order status changing from "packed" to "shipped", a price ticker, a chat, a dashboard. HTTP is request-response: the client asks, the server answers. To get updates, the client can keep asking (**polling**), or the server can keep a connection open and push.

**Server-sent events** (SSE) keep one HTTP response open and stream events from server to browser: simple, works through most proxies, reconnects automatically. **WebSockets** upgrade the connection to a full two-way channel, needed for chat, collaboration and games. Both hold connections open, which changes how you scale and load-balance.

**Words you'll meet below**

- **Short polling**: asking every few seconds.
- **Long polling**: the server holds a request until there's news or a timeout.
- **Server-sent events (SSE)**: a one-way stream of text events over HTTP (`text/event-stream`).
- **WebSocket**: a full-duplex connection upgraded from HTTP.
- **STOMP**: a simple messaging protocol often used over WebSockets in Spring.
- **Sticky sessions**: routing a client's connections to the same server instance.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Real-time web went from long-polling hacks (Comet) to standard SSE and WebSockets around 2011. Today there are managed services (Pusher, Ably, AWS API Gateway WebSockets) and newer options like WebTransport. Behind the connections there's almost always a message broker distributing events across servers.

**In this track.** Push is the alternative to polling for [long-running operations]({{ site.baseurl }}/api/long-running/); [gRPC]({{ site.baseurl }}/api/grpc/) and [GraphQL]({{ site.baseurl }}/api/graphql/) subscriptions offer streaming too. Long-lived connections need special care with [rate limiting]({{ site.baseurl }}/api/rate-limiting/) and gateway timeouts.

**Where it shows up.** Order tracking pages in the Vue frontend, notifications, dashboards, collaborative editing, and Spring's `SseEmitter`, WebFlux `Flux` streams (see [reactive]({{ site.baseurl }}/conc/reactive/)) and `spring-websocket`.

</details>

## The idea

- **Polling is fine** when updates are infrequent and a few seconds' delay is acceptable; it's simple, cacheable and stateless.
- **SSE** for server-to-client streams: notifications, progress, live feeds. Built-in reconnection with `Last-Event-ID`. Text only.
- **WebSockets** when the client sends frequently too (chat, collaborative editing, games).
- **Scaling:** each instance holds its own connections, so an event produced on instance A must reach clients connected to instance B. Use a broker (Redis pub/sub, Kafka, RabbitMQ) to fan out.
- **Infrastructure:** raise idle timeouts on load balancers, send heartbeats, and plan for many concurrent connections per instance (virtual threads or WebFlux help).
- **Authenticate** the connection at upgrade time and re-check authorisation for each subscription.

## In code

```java
@GetMapping(path = "/api/orders/{id}/events", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
SseEmitter orderEvents(@PathVariable String id) {
    SseEmitter emitter = new SseEmitter(Duration.ofMinutes(30).toMillis());
    Subscription sub = orderEvents.subscribe(id, e -> {
        try { emitter.send(SseEmitter.event().id(e.id()).name(e.type()).data(e)); }
        catch (IOException ex) { emitter.completeWithError(ex); }
    });
    emitter.onCompletion(sub::cancel);
    emitter.onTimeout(sub::cancel);
    return emitter;
}
```

```javascript
// Vue client
const es = new EventSource(`/api/orders/${id}/events`, { withCredentials: true });
es.addEventListener('order.shipped', e => { status.value = JSON.parse(e.data).status; });
```

## Pitfalls & production gotchas

- **Load balancer idle timeouts** (often 60 s) cut quiet streams; send heartbeat comments.
- **Events lost between instances** without a broker for fan-out.
- **Thread-per-connection** on platform threads limits you to a few hundred clients; use virtual threads or WebFlux.
- **Browser connection limits**: HTTP/1.1 allows about six connections per host, and each SSE stream takes one; HTTP/2 removes the problem.
- **Unauthorised subscriptions**: checking auth on connect but not whether the user may see *that* order's events.

## Interview angle

> **SSE vs WebSockets?** SSE is one-way server push over plain HTTP with automatic reconnection; WebSockets are two-way and need more infrastructure.
>
> **How do you scale real-time connections across many instances?** Each instance holds its connections; a broker fans events out to all instances.
>
> **When is polling good enough?** Infrequent updates, tolerance for a few seconds' delay, or when simplicity and caching matter more than immediacy.

## My notes

<p class="empty">Nothing here yet.</p>
