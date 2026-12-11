---
layout: concept
track: boot
n: 17
slug: http-clients
title: "RestClient & HTTP Interfaces"
gist: "Call other services with a fluent, synchronous client or a declarative interface, and always set timeouts."
layers: [service]
permalink: /boot/http-clients/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Most services call other services: a payment provider, an address validator, another team's API. Your code needs to build the request, send it, check the status, and turn the JSON reply back into Java objects.

Spring 6 offers **RestClient**, a modern, fluent client for this, and **HTTP interfaces**, where you write a Java interface describing the remote API and Spring generates the implementation. Whichever you use, the most important settings are not in the happy path: timeouts, retries and what happens when the other side is slow or down.

**Words you'll meet below**

- **`RestClient`**: Spring 6.1's synchronous, fluent HTTP client, the successor to `RestTemplate`.
- **`WebClient`**: the reactive, non-blocking client from WebFlux.
- **HTTP interface**: a Java interface annotated with `@GetExchange` etc., implemented by Spring.
- **Connect / read timeout**: how long to wait to open a connection / to receive a response.
- **Circuit breaker**: stops calling a failing service for a while so failures don't cascade.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** In a microservice system, every network call can be slow or fail, and a slow dependency without a timeout takes your service down with it. Resilience libraries (Resilience4j, formerly Netflix Hystrix), service meshes and HTTP interfaces like Feign all grew out of that lesson. Microservices patterns are a track on the roadmap.

**In this track.** Clients are beans you build once and inject (see [dependency injection]({{ site.baseurl }}/boot/ioc-di/)), configured from [externalized config]({{ site.baseurl }}/boot/externalized-config/). Calls inside a [`@Transactional`]({{ site.baseurl }}/boot/transactional/) method hold a database connection the whole time, and parallel calls can use [`@Async` or virtual threads]({{ site.baseurl }}/boot/async-scheduling/). Responses worth reusing can be [cached]({{ site.baseurl }}/boot/caching/).

**Where it shows up.** Every integration. Missing timeouts are behind a large share of cascading outages: one slow partner fills your thread pool and you go down too.

</details>

## The idea

- `RestTemplate` is in maintenance mode. Use `RestClient` for blocking code (fine with virtual threads) and `WebClient` only in reactive apps.
- Build clients from the auto-configured `RestClient.Builder`, which carries Boot's JSON converters and observability.
- **Set timeouts** through the request factory or, in Boot 3.4, `spring.http.client.*` properties.
- 4xx/5xx responses throw by default; handle them with `onStatus`.
- Add retries only for idempotent calls, with backoff, and a circuit breaker around unreliable dependencies.

## In code

```java
@Configuration
class ClientsConfig {
    @Bean
    RestClient catalogClient(RestClient.Builder builder, CatalogProperties props) {
        var settings = ClientHttpRequestFactorySettings.defaults()
                .withConnectTimeout(Duration.ofSeconds(2))
                .withReadTimeout(Duration.ofSeconds(3));
        return builder.baseUrl(props.baseUrl())
                .requestFactory(ClientHttpRequestFactoryBuilder.detect().build(settings))
                .build();
    }

    @Bean
    CatalogApi catalogApi(RestClient catalogClient) {
        return HttpServiceProxyFactory.builderFor(RestClientAdapter.create(catalogClient))
                .build().createClient(CatalogApi.class);
    }
}

public interface CatalogApi {                       // declarative: Spring implements it
    @GetExchange("/products/{sku}")
    Product product(@PathVariable String sku);
}

// fluent style, with error mapping
Product p = catalogClient.get().uri("/products/{sku}", sku)
        .retrieve()
        .onStatus(s -> s.value() == 404, (req, res) -> { throw new ProductNotFoundException(sku); })
        .body(Product.class);
```

## Pitfalls & production gotchas

- **No timeouts.** Some default clients wait forever. Always set connect and read timeouts.
- **Retrying non-idempotent calls.** Retrying a `POST /payments` can charge twice. Use idempotency keys or don't retry.
- **Retry storms.** Every layer retrying three times multiplies traffic during an outage. Retry in one place, with backoff and jitter.
- **Calling the network inside a transaction** (see [`@Transactional`]({{ site.baseurl }}/boot/transactional/)).
- **Building a new client per call** throws away connection pooling.

## Interview angle

> **`RestTemplate`, `RestClient` or `WebClient`?** `RestClient` for new blocking code, `WebClient` for reactive code; `RestTemplate` only in existing code.
>
> **How do you make outbound calls resilient?** Timeouts, limited retries with backoff for idempotent calls, a circuit breaker, a bulkhead and a fallback.
>
> **What is an HTTP interface?** A Java interface with `@HttpExchange` annotations that Spring implements, similar to Feign.

## My notes

<p class="empty">Nothing here yet.</p>
