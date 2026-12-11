---
layout: concept
track: api
n: 17
slug: grpc
title: "gRPC & Protocol Buffers"
gist: "Contract-first RPC over HTTP/2 with compact binary messages, generated clients and streaming, ideal between internal services."
layers: [client, controller]
permalink: /api/grpc/
---

<div class="intro" markdown="1">

**New to this? Start here.**

REST with JSON is great for public APIs and browsers. Between your own services, sending text JSON and hand-writing clients is slower and looser than it needs to be.

**gRPC** is a framework from Google for calling methods on remote services. You define services and messages in a `.proto` file with **Protocol Buffers**; tools generate typed client and server code in Java, Go, Python and more. Messages are compact binary, calls run over **HTTP/2** with multiplexing, and streaming in either direction is built in.

**Words you'll meet below**

- **RPC**: remote procedure call; calling a function on another machine as if it were local.
- **Protocol Buffers (protobuf)**: a language-neutral schema and binary serialisation format.
- **`.proto` file**: the contract defining services, methods and messages.
- **Unary / streaming RPC**: one request, one response / a stream of messages in one or both directions.
- **Deadline**: the time by which a call must complete, propagated to downstream calls.
- **Field number**: the stable numeric tag identifying each field on the wire.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** RPC frameworks have a long history (Sun RPC, CORBA, Java RMI, Thrift). gRPC, open-sourced in 2015, is now the standard for internal service-to-service calls in many companies and in cloud infrastructure (Kubernetes components, Envoy, etcd). Browsers can't call it directly without gRPC-Web or a gateway.

**In this track.** gRPC is the RPC counterpart to [REST]({{ site.baseurl }}/api/rest-principles/), with the `.proto` file playing the role of [OpenAPI]({{ site.baseurl }}/api/openapi/). Its compatibility rules are a strict form of [API evolution]({{ site.baseurl }}/api/api-evolution/), and its streaming overlaps with [real-time APIs]({{ site.baseurl }}/api/realtime/).

**Where it shows up.** Internal high-throughput service calls, mobile backends, streaming telemetry, and Spring's gRPC support (Spring gRPC) alongside REST controllers.

</details>

## The idea

- Define the contract in `.proto`, generate code at build time (Maven or Gradle plugin).
- **Compatibility:** never reuse or change field numbers; add new fields with new numbers; mark removed numbers `reserved`. Unknown fields are ignored, so additive changes are safe.
- **Deadlines** on every call, propagated downstream; status codes like `DEADLINE_EXCEEDED`, `UNAVAILABLE`, `NOT_FOUND` replace HTTP statuses.
- **Load balancing** needs care: HTTP/2 keeps long-lived connections, so connection-level balancers send all calls to one pod; use client-side balancing or a service mesh.
- **Debugging** binary traffic needs tools like `grpcurl` and server reflection.

## In code

```protobuf
syntax = "proto3";
package acme.pricing.v1;
option java_multiple_files = true;

service PricingService {
  rpc GetPrice (GetPriceRequest) returns (Price);
  rpc WatchPrices (WatchPricesRequest) returns (stream Price);   // server streaming
}

message GetPriceRequest { string sku = 1; string currency = 2; }
message Price {
  string sku = 1;
  string amount = 2;          // decimal as string
  string currency = 3;
  reserved 4;                 // was 'discount'; never reuse
}
```

```java
@GrpcService
class PricingGrpc extends PricingServiceGrpc.PricingServiceImplBase {
    @Override
    public void getPrice(GetPriceRequest req, StreamObserver<Price> out) {
        var p = pricing.price(req.getSku(), req.getCurrency());
        out.onNext(Price.newBuilder().setSku(req.getSku()).setAmount(p.toPlainString()).setCurrency(req.getCurrency()).build());
        out.onCompleted();
    }
}

// client with a deadline
Price price = stub.withDeadlineAfter(300, TimeUnit.MILLISECONDS)
                  .getPrice(GetPriceRequest.newBuilder().setSku("TEA-001").setCurrency("USD").build());
```

## Pitfalls & production gotchas

- **Reusing field numbers** corrupts data between old and new versions.
- **No deadlines**: calls hang and resources pile up across the call chain.
- **L4 load balancers** pin all traffic to one backend because of long-lived HTTP/2 connections.
- **Browser clients** need gRPC-Web or a REST gateway (transcoding).
- **Proto3 defaults**: unset scalar fields read as zero or empty string; use `optional` or wrapper types when "not set" matters.

## Interview angle

> **When would you choose gRPC over REST?** Internal service-to-service calls needing performance, strict contracts, generated clients or streaming; REST for public and browser-facing APIs.
>
> **How does protobuf stay backward compatible?** Fields are identified by numbers; unknown fields are skipped, so you add fields with new numbers and never reuse old ones.
>
> **Why is load balancing gRPC tricky?** Long-lived multiplexed HTTP/2 connections defeat connection-level balancing; use request-level (L7) or client-side balancing.

## My notes

<p class="empty">Nothing here yet.</p>
