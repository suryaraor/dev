---
layout: concept
track: test
n: 16
slug: coverage-mutation
title: "Code Coverage & Mutation Testing"
gist: "Coverage shows what tests execute, not what they check; mutation testing shows whether tests would actually catch bugs."
layers: [service]
permalink: /test/coverage-mutation/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Code coverage** tools (JaCoCo in Java) record which lines and branches run during tests. It's useful for finding untested code: if the refund path has 0% coverage, nothing tests refunds. But coverage can't tell whether tests *check* anything. A test that calls every method and asserts nothing reaches 100% coverage.

**Mutation testing** (PIT in Java) measures test quality directly. It makes small changes to your code (flip a `>` to `>=`, remove a method call, return `null`) and runs your tests against each **mutant**. If tests still pass, the mutant **survived**: a real bug of that kind would go unnoticed. The surviving mutants point straight at weak assertions.

**Words you'll meet below**

- **Line / branch coverage**: share of lines / decision branches executed by tests.
- **JaCoCo**: the standard Java coverage tool.
- **Mutant**: a copy of the code with one small deliberate change.
- **Killed / survived mutant**: detected by a failing test / not detected.
- **Mutation score**: share of mutants killed.
- **PIT (Pitest)**: the standard Java mutation testing tool.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Coverage targets became popular and then notorious (Goodhart's law: a measure that becomes a target stops being a good measure). Mutation testing is decades old but became practical with fast tools like PIT and incremental analysis; Google and others run it on code reviews.

**In this track.** Coverage and mutation results guide where to add [unit]({{ site.baseurl }}/test/junit5/) and [parameterised]({{ site.baseurl }}/test/parameterized-tests/) tests and improve [assertions]({{ site.baseurl }}/test/assertj/); they run in [CI]({{ site.baseurl }}/test/tests-in-ci/).

**Where it shows up.** Pull request coverage reports, quality gates in SonarQube, debates about coverage thresholds, and PIT reports on core domain modules.

</details>

## The idea

- **Use coverage to find gaps**, not as a target to hit; review uncovered critical code, ignore trivial code.
- **Branch coverage** says more than line coverage for business logic.
- **Coverage on new code** in pull requests is a more useful signal than a global number.
- **Run mutation testing** on core domain modules (pricing, rules, calculations), incrementally in CI or periodically; it's too slow for the whole codebase on every build.
- **Each surviving mutant** is a question: is the behaviour untested, or is the mutant equivalent (no observable difference)?

## In code

```xml
<plugin>
  <groupId>org.jacoco</groupId>
  <artifactId>jacoco-maven-plugin</artifactId>
  <executions>
    <execution><goals><goal>prepare-agent</goal></goals></execution>
    <execution><id>report</id><phase>verify</phase><goals><goal>report</goal></goals></execution>
  </executions>
</plugin>
<plugin>
  <groupId>org.pitest</groupId>
  <artifactId>pitest-maven</artifactId>
  <configuration>
    <targetClasses><param>com.acme.orders.domain.*</param></targetClasses>
    <mutators><mutator>STRONGER</mutator></mutators>
    <withHistory>true</withHistory>              <!-- incremental analysis -->
  </configuration>
  <dependencies><dependency><groupId>org.pitest</groupId><artifactId>pitest-junit5-plugin</artifactId><version>1.2.1</version></dependency></dependencies>
</plugin>
```

```text
PIT report (excerpt)
DiscountPolicy.java:14  changed conditional boundary  (>= to >)   SURVIVED
  -> no test checks an order of exactly 50.00; add the boundary case
OrderService.java:41    removed call to events.publishEvent      KILLED by CheckoutServiceTest
```

## Pitfalls & production gotchas

- **Coverage thresholds** encouraging assertion-free tests.
- **100% coverage goals**, spending time on getters and generated code.
- **Running PIT on everything every build**, making CI unbearably slow.
- **Ignoring surviving mutants** in core logic.

## Interview angle

> **Is high code coverage a sign of good tests?** Not by itself; it shows code was executed, not that behaviour was verified.
>
> **What is mutation testing?** Introducing small code changes and checking whether tests fail; surviving mutants reveal gaps in assertions.
>
> **How would you use coverage sensibly?** To find untested critical code and track coverage of new changes, not as a global target.

## My notes

<p class="empty">Nothing here yet.</p>
