---
layout: concept
track: micro
n: 20
slug: contract-testing
title: "Contract Testing Between Services"
gist: "Verify that providers still satisfy what consumers actually use, in each pipeline, without spinning up the whole system."
layers: [client, controller]
permalink: /micro/contract-testing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

How do you know a change to the orders service won't break the five services that call it, or the three that consume its events? End-to-end tests with every service running are slow, flaky and only cover a few paths. Unit tests with mocks prove nothing about the real provider: the mock says whatever you wrote in it.

**Contract tests** sit in between. A **contract** captures what a consumer expects from a provider: this request, this response shape, this event's fields. The consumer tests against a stub generated from the contract; the provider runs the same contract against its real code in its own build. If the provider changes something a consumer relies on, the provider's build fails, before deployment.

**Words you'll meet below**

- **Contract**: a machine-readable description of an expected interaction.
- **Consumer-driven contract**: contracts written from the consumer's needs.
- **Provider verification**: running the contracts against the real provider.
- **Pact / Spring Cloud Contract**: popular contract-testing tools.
- **Pact Broker**: stores contracts and verification results, answering "can I deploy?".
- **Stub runner / WireMock**: fake providers generated from contracts for consumer tests.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The testing pyramid for microservices puts many unit tests at the bottom, contract and component tests in the middle, and very few end-to-end tests on top. Pact works across languages; Spring Cloud Contract fits Spring-only fleets. Schema registries do a similar job for event payloads.

**In this track.** Contracts protect [API evolution]({{ site.baseurl }}/api/api-evolution/) and [event schemas]({{ site.baseurl }}/micro/event-driven/), and let services be deployed independently, the point of [microservices]({{ site.baseurl }}/micro/monolith-vs-microservices/). Component tests use [Testcontainers]({{ site.baseurl }}/boot/testing-slices/).

**Where it shows up.** CI pipelines with "can-i-deploy" checks, consumer teams publishing expectations, and breaking changes caught before release instead of in production.

</details>

## The idea

1. **Consumer** writes tests against a mock provider, recording the interactions it uses into a contract.
2. Contract is **published** (Pact Broker or a shared repo).
3. **Provider** build replays each consumer's contracts against its real API (with test data set up per interaction).
4. **can-i-deploy**: before releasing either side, check that the versions in each environment are compatible.

Guidelines:

- **Contracts describe what the consumer uses**, not the whole response; extra provider fields must not break them.
- **Use matchers** (type, regex) rather than exact values.
- **Provider states** set up data for each interaction ("order 981 exists").
- **Keep a few end-to-end tests** for critical journeys; contracts don't test business flows across services.

## In code

```java
// consumer side (Pact JVM, JUnit 5): shipping expects this from orders
@ExtendWith(PactConsumerTestExt.class)
@PactTestFor(providerName = "orders")
class OrdersClientPactTest {
    @Pact(consumer = "shipping")
    V4Pact orderById(PactDslWithProvider builder) {
        return builder
            .given("order 981 exists")
            .uponReceiving("get order 981")
                .path("/api/orders/981").method("GET")
            .willRespondWith()
                .status(200)
                .body(new PactDslJsonBody()
                    .stringType("id", "981")
                    .stringMatcher("status", "OPEN|PAID|SHIPPED", "PAID")
                    .object("shipTo").stringType("postalCode", "66210").closeObject())
            .toPact(V4Pact.class);
    }

    @Test
    void readsOrder(MockServer server) {
        var client = new OrdersClient(RestClient.create(server.getUrl()));
        assertThat(client.get("981").status()).isEqualTo("PAID");
    }
}

// provider side: verify all consumers' contracts against the running app
@Provider("orders")
@PactBroker
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class OrdersProviderPactTest {
    @LocalServerPort int port;
    @BeforeEach void target(PactVerificationContext ctx) { ctx.setTarget(new HttpTestTarget("localhost", port)); }
    @TestTemplate @ExtendWith(PactVerificationInvocationContextProvider.class)
    void verify(PactVerificationContext ctx) { ctx.verifyInteraction(); }
    @State("order 981 exists") void order981() { testData.order("981", "PAID", "66210"); }
}
```

## Pitfalls & production gotchas

- **Contracts that assert everything**, so any provider change fails them.
- **Provider-written contracts** that describe the API rather than what consumers use.
- **Not wiring can-i-deploy** into the pipeline, so failures are noticed after deployment.
- **Treating contracts as functional tests** of the provider's business logic.
- **Forgetting events**: message contracts (or a schema registry) are as important as HTTP ones.

## Interview angle

> **What is consumer-driven contract testing?** Consumers define the interactions they rely on; providers verify those contracts in their own builds, catching breaking changes before deployment.
>
> **Why not just end-to-end tests?** They're slow, flaky, need everything running and cover few paths; contracts give fast, targeted compatibility checks per service.
>
> **How do you avoid brittle contracts?** Specify only fields the consumer uses, with type or pattern matchers instead of exact values.

## My notes

<p class="empty">Nothing here yet.</p>
