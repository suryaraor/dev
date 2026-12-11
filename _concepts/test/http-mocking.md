---
layout: concept
track: test
n: 12
slug: http-mocking
title: "Mocking HTTP Dependencies with WireMock"
gist: "Stand in for external APIs with a real HTTP server that returns scripted responses, including errors, delays and malformed data."
layers: [client, service]
permalink: /test/http-mocking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Your service calls a payment provider, a shipping API and another team's inventory service. In tests you can't (and shouldn't) call them for real: they're slow, cost money, need credentials, and can't be made to fail on demand. Mocking the Java client class with Mockito skips everything that actually breaks: URL building, headers, JSON mapping, timeouts, error handling.

**WireMock** runs a real HTTP server in your test. You script it: "for `GET /stock/TEA-001`, return this JSON", "for the charge endpoint, wait three seconds", "return a 503 twice, then succeed". Your real HTTP client makes real requests over the network to it, so the whole integration path is tested.

**Words you'll meet below**

- **Stub mapping**: a request matcher plus a scripted response.
- **Request matching**: by method, URL, headers, query, body (JSON path, equality).
- **Fault injection**: delays, connection resets, malformed responses.
- **Scenarios**: stateful stubs that change response after each call.
- **Request verification**: asserting which requests the server received.
- **Recording**: capturing real API traffic as stubs (use with care).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** HTTP-level mocking is the standard way to test integrations: WireMock in Java, MockServer, and MSW in JavaScript. Contract tests go further by checking stubs against the real provider. WireMock also runs standalone for local development and in containers.

**In this track.** WireMock tests the client side of [HTTP clients]({{ site.baseurl }}/boot/http-clients/) and resilience such as [timeouts, retries]({{ site.baseurl }}/micro/timeouts-retries/) and [circuit breakers]({{ site.baseurl }}/micro/circuit-breaker/); it's a kind of [fake]({{ site.baseurl }}/test/test-doubles/); stubs can be verified against providers with [contract testing]({{ site.baseurl }}/micro/contract-testing/).

**Where it shows up.** Integration tests for payment, shipping and identity-provider clients, resilience tests, and local development against unavailable partner APIs.

</details>

## The idea

- **Point the client at WireMock** through configuration (the base URL property), not code changes.
- **Test error paths**: 4xx, 5xx, timeouts, connection resets, invalid JSON.
- **Verify important requests**: headers (auth, idempotency keys) and body.
- **Keep stubs realistic**: copy from the provider's documentation or contracts, including error bodies.
- **Scenarios** for retry logic (fail, fail, succeed).
- **Don't over-match**: match on what matters, so stubs don't break on harmless changes.

## In code

```java
@SpringBootTest
@EnableWireMock(@ConfigureWireMock(name = "inventory", baseUrlProperties = "inventory.base-url"))
class InventoryClientIT {
    @InjectWireMock("inventory") WireMockServer inventory;
    @Autowired InventoryClient client;

    @Test
    void readsStock() {
        inventory.stubFor(get("/stock/TEA-001")
            .willReturn(okJson("""
                {"sku":"TEA-001","available":42}""")));
        assertThat(client.stock("TEA-001").available()).isEqualTo(42);
        inventory.verify(getRequestedFor(urlEqualTo("/stock/TEA-001")).withHeader("Accept", containing("json")));
    }

    @Test
    void retriesThenSucceeds() {
        inventory.stubFor(get("/stock/TEA-001").inScenario("flaky").whenScenarioStateIs(STARTED)
            .willReturn(serviceUnavailable()).willSetStateTo("second"));
        inventory.stubFor(get("/stock/TEA-001").inScenario("flaky").whenScenarioStateIs("second")
            .willReturn(okJson("""
                {"sku":"TEA-001","available":7}""")));
        assertThat(client.stock("TEA-001").available()).isEqualTo(7);
        inventory.verify(2, getRequestedFor(urlEqualTo("/stock/TEA-001")));
    }

    @Test
    void timesOutOnSlowResponses() {
        inventory.stubFor(get("/stock/TEA-001").willReturn(okJson("{}").withFixedDelay(3_000)));
        assertThatThrownBy(() -> client.stock("TEA-001")).isInstanceOf(InventoryUnavailableException.class);
    }
}
```

## Pitfalls & production gotchas

- **Mocking the client class** instead of HTTP, so serialization and error mapping are untested.
- **Stubs drifting** from the real API; refresh from docs or verify with contracts.
- **Only happy-path stubs**, leaving resilience code untested.
- **Recorded stubs with real customer data or tokens** committed to the repo.

## Interview angle

> **Why mock at the HTTP level rather than the client class?** It exercises URL building, headers, serialization, error mapping and timeouts, the parts that actually break.
>
> **How would you test retry logic against an external API?** WireMock scenarios returning failures and then success, verifying the number of requests.
>
> **How do you keep HTTP stubs honest?** Base them on provider docs or contracts, and verify contracts against the real provider.

## My notes

<p class="empty">Nothing here yet.</p>
