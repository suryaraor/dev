---
layout: track
slug: test
title: "Testing"
permalink: /test/
---

## Why this track

A test suite is only valuable if people trust it, it runs fast, and it catches the bugs that actually reach production. Most of those bugs live at the boundaries (SQL, JSON, configuration, HTTP calls, time), which is exactly where mock-heavy unit tests don't look. This track covers the tools (JUnit 5, AssertJ, Mockito, Spring's test slices, Testcontainers, WireMock) and the judgement: what to test at which level, how to keep tests deterministic, how to measure whether they'd catch bugs, and how to get legacy code under test.

### At a glance

| | |
|---|---|
| Stack | JUnit 5, AssertJ, Mockito 5, Spring Boot test slices, Testcontainers, WireMock, ArchUnit, PIT, Gatling |
| Prerequisites | [Spring Boot](../boot/) and [JPA & Hibernate](../jpa/) |
| The one-sentence summary | Test behaviour, not implementation; use real infrastructure at the boundaries; never accept a flaky test |

### Track map

**1 · Foundations**: [Test strategy](test-strategy/) · [JUnit 5](junit5/) · [Parameterised tests](parameterized-tests/) · [AssertJ](assertj/) · [Test data builders](test-data/)

**2 · Isolation**: [Mockito](mockito/) · [Fakes, stubs & mocks](test-doubles/) · [Time & randomness](time-and-randomness/) · [WireMock](http-mocking/)

**3 · Spring & real infrastructure**: [Spring Boot integration tests](spring-boot-tests/) · [Controllers with MockMvc](web-layer-tests/) · [Repositories & SQL](data-layer-tests/) · [Testcontainers](testcontainers/)

**4 · Practice & quality**: [TDD](tdd/) · [Flaky tests](flaky-tests/) · [Coverage & mutation testing](coverage-mutation/) · [Architecture tests](architecture-tests/) · [Legacy code](legacy-code/)

**5 · Beyond correctness**: [Load & performance testing](performance-testing/) · [Tests in CI](tests-in-ci/)

## My notes

<p class="empty">Nothing here yet.</p>
