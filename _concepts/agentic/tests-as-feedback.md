---
layout: concept
track: agentic
n: 13
slug: tests-as-feedback
title: "Tests, Types & Checks as the Agent's Feedback"
gist: "Agents improve when the environment tells them they are wrong: fast tests, compilers, linters and reproducible checks turn guessing into iterating."
layers: [client, container]
permalink: /agentic/tests-as-feedback/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A person learns that code is wrong by running it. So does an agent, if you let it. The single largest factor in coding-agent quality is a **fast, trustworthy feedback signal**: a compiler that rejects bad types, a test suite that fails on wrong behaviour, a linter, a script that reproduces the bug. With it, the agent iterates: change, check, read the failure, fix. Without it, the agent can only reason about whether the code looks right.

This makes ordinary engineering hygiene more valuable than ever. Good test coverage, fast unit tests, strict types, reproducible builds and one-command checks are now also the agent's eyes.

**Words you'll meet below**

**Words you'll meet below**

- **Feedback signal**: anything that tells the agent objectively whether it is right.
- **Test-first for agents**: writing the failing test before the fix, then making it pass.
- **Reproduction script**: a command that shows the bug every time.
- **Fast inner loop**: checks that run in seconds, so the agent uses them often.
- **Reward hacking**: making checks pass without solving the problem, for example by weakening a test.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Test-driven development was always about fast feedback for humans. It turns out to be even more valuable for agents, which iterate quickly and never get bored of rerunning a test.

**In this track.** Self-checking in general is ({{ site.baseurl }}/agentic/evaluator-optimizer/); the loop is ({{ site.baseurl }}/agentic/agentic-coding-loop/); enforcing checks with hooks is ({{ site.baseurl }}/claude/claude-code-hooks/). Java testing practice is the ({{ site.baseurl }}/test/test-strategy/) page and its track.

**Where it shows up.** Bug fixing, refactoring, migrations and any change with good test coverage; agent quality on a codebase tracks its test quality.

</details>

## The idea

- **Reproduce first**: a failing test or script before any fix.
- **Make checks fast and one-command**: the agent will run them after every change.
- **Strict compilation and types**: Java's compiler is a free, instant evaluator.
- **Protect the tests**: say that tests define the behaviour and must not be weakened; review test changes closely.
- **Run the slow suite at the end**, the fast one in the loop.
- **When there are no tests, have the agent write characterisation tests** before changing legacy code.

## In code

```text
> Bug ORD-877: totals are off by one cent for some multi-currency carts.
  1. Write a failing test in CartTotalsTest that reproduces it (use the cart in ORD-877).
  2. Run it and show me the failure. Don't fix yet.
> (test fails as expected)
> Now fix it. Do not change the test. Run CartTotalsTest, then the whole unit suite.
```

```java
@Test
void multiCurrencyTotalRoundsOnceAtTheEnd() {             // written by the agent, reviewed by me
    var cart = cart(line("19.99", "EUR"), line("5.01", "USD"));
    var total = totals.inCurrency(cart, "USD", rates(Map.of("EUR", "1.0837")));
    assertThat(total).isEqualByComparingTo("26.67");
}
```

## Pitfalls & production gotchas

- **No reproducible check**, so the agent declares victory based on reading the code.
- **Tests the agent weakens or deletes** to make the build green.
- **A 20-minute suite as the inner loop**, which the agent runs rarely or times out on.
- **Flaky tests** that teach the agent to ignore failures.
- **Mocks that test nothing**, giving false confidence.

## Interview angle

> **Why do tests matter even more with coding agents?** They give the agent an objective signal to iterate against instead of guessing.
>
> **How do you stop an agent gaming the tests?** State that tests define behaviour, forbid weakening them, and review test diffs closely.
>
> **What do you do on a legacy codebase without tests?** Have the agent write characterisation tests of current behaviour before changing it.

## My notes

<p class="empty">Nothing here yet.</p>
