---
layout: concept
track: test
n: 1
slug: test-strategy
title: "Test Strategy: Pyramid, Trophy & What to Test"
gist: "Many fast tests of logic, a solid layer of integration tests against real infrastructure, and a few end-to-end checks, chosen by risk."
layers: [client, controller, service, repository, db]
permalink: /test/test-strategy/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Tests exist to let you change code with confidence. A suite that's slow, flaky or tests the wrong things does the opposite: people stop running it, stop trusting it, and stop refactoring. So the question isn't "how many tests?" but "which tests give the most confidence per minute of runtime and per hour of maintenance?".

The classic **test pyramid** says: many fast unit tests, fewer integration tests, very few end-to-end tests. Modern variations (the "trophy", the "honeycomb" for microservices) shift weight towards **integration tests**, because with Spring Boot and Testcontainers, testing against a real database is cheap and catches the bugs that matter. The right mix depends on where your risks are.

**Words you'll meet below**

- **Unit test**: tests a small piece of logic in isolation, in milliseconds.
- **Integration test**: tests components together with real infrastructure (database, broker).
- **End-to-end test**: tests the deployed system through its external interfaces.
- **Test pyramid / trophy / honeycomb**: models for balancing test types.
- **Regression**: a bug where something that worked stops working.
- **Confidence**: how sure you are the system works after the suite passes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Mike Cohn's pyramid (2009) was a reaction to slow UI-test suites. Kent C. Dodds' testing trophy and Spotify's honeycomb reflect cheaper integration testing and the realisation that most bugs live at boundaries: SQL, serialization, configuration, network calls. Test strategy is ultimately risk management, the same reasoning as in [software testing basics](https://suryarao.in/msds/ds/testing/).

**In this track.** The layers map to [JUnit]({{ site.baseurl }}/test/junit5/) and [Mockito]({{ site.baseurl }}/test/mockito/) for units, [Spring Boot tests]({{ site.baseurl }}/test/spring-boot-tests/) and [Testcontainers]({{ site.baseurl }}/test/testcontainers/) for integration, and contract and end-to-end tests at the top. Other tracks test [security]({{ site.baseurl }}/sec/security-testing/), [concurrency]({{ site.baseurl }}/conc/testing-concurrency/) and [the frontend]({{ site.baseurl }}/web/testing-frontend/).

**Where it shows up.** Team agreements on what "done" means, CI pipeline design, code reviews asking "where's the test?", and the post-incident question "why didn't a test catch this?".

</details>

## The idea

| Kind | Tests | Speed | Count | Catches |
|---|---|---|---|---|
| Unit | Domain logic, calculations, validation, mappers | ms | Many | Logic errors |
| Slice / component | Controller with MockMvc, repository with a real DB | 100s of ms | Plenty | Mapping, SQL, JSON, config |
| Integration | Service + DB + broker via Testcontainers | Seconds | Good number | Boundary and wiring bugs |
| Contract | Provider vs consumer expectations | Seconds | Per interaction | Breaking API changes |
| End-to-end | Critical user journeys | Minutes | Few | Deployment and cross-service issues |

What to test, by priority:

- **Business rules** with many cases (unit, parameterised).
- **Everything that crosses a boundary**: SQL queries, JSON shapes, security rules, message handling (integration).
- **Bugs you fixed**: a regression test for each.
- **Not**: getters, framework behaviour, trivial delegation, private methods directly.

## In code

```text
src/test/java/com/acme/orders
 ├── domain/OrderTest.java                    unit: pricing rules, state transitions
 ├── domain/DiscountPolicyTest.java           unit, parameterised
 ├── api/OrderControllerTest.java             @WebMvcTest: JSON, validation, status codes, security
 ├── persistence/OrderRepositoryIT.java       @DataJpaTest + Testcontainers PostgreSQL
 ├── messaging/PaymentListenerIT.java         @SpringBootTest + Kafka container
 └── contract/OrdersProviderPactIT.java       provider verification
```

```xml
<!-- surefire runs *Test (fast), failsafe runs *IT (integration) in `mvn verify` -->
<plugin><artifactId>maven-surefire-plugin</artifactId></plugin>
<plugin>
  <artifactId>maven-failsafe-plugin</artifactId>
  <executions><execution><goals><goal>integration-test</goal><goal>verify</goal></goals></execution></executions>
</plugin>
```

## Pitfalls & production gotchas

- **The ice-cream cone**: few unit tests, lots of slow, flaky UI tests.
- **Mock-heavy "unit" tests** of services that only verify calls to mocks, catching nothing real.
- **Testing implementation details**, so every refactor breaks dozens of tests.
- **Coverage targets as goals**, producing tests without assertions.
- **No tests at boundaries** (SQL, JSON), where production bugs actually happen.

## Interview angle

> **Explain the test pyramid.** Many fast unit tests, fewer integration tests, very few end-to-end tests, balancing confidence, speed and maintenance.
>
> **How has it changed with Testcontainers?** Integration tests against real dependencies became cheap and reliable, so many teams invest more in them (the trophy or honeycomb shape).
>
> **What would you not unit-test?** Trivial getters, framework behaviour, simple delegation and private methods; test them through public behaviour.

## My notes

<p class="empty">Nothing here yet.</p>
