---
layout: concept
track: test
n: 13
slug: tdd
title: "Test-Driven Development"
gist: "Write a failing test, make it pass simply, then refactor; a design technique as much as a testing one."
layers: [service]
permalink: /test/tdd/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Test-driven development** reverses the usual order: before writing code, you write a small test describing the next bit of behaviour, watch it fail, write just enough code to make it pass, then clean up the design while the tests stay green. **Red, green, refactor**, in cycles of minutes.

The point isn't just having tests. Writing the test first forces you to think about the behaviour and the interface from the caller's point of view, and makes hard-to-test designs (hidden dependencies, giant methods) painful immediately, when they're cheap to change. TDD works best for logic with clear rules; it's less natural for exploratory UI work or glue code.

**Words you'll meet below**

- **Red / green / refactor**: failing test, passing code, improved design.
- **Baby steps**: the smallest change that moves forward.
- **Triangulation**: adding examples until the general solution is forced.
- **Outside-in TDD**: starting from an acceptance test and working inward with mocks.
- **Inside-out (classic) TDD**: starting from domain units and building outward.
- **Acceptance test**: a test of a feature from the user's point of view.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Kent Beck popularised TDD with Extreme Programming around 2000. Studies show mixed results on speed but generally better design and fewer defects; many experienced engineers use it selectively. BDD (behaviour-driven development) is a related practice emphasising examples in business language.

**In this track.** TDD uses [JUnit]({{ site.baseurl }}/test/junit5/), [parameterised tests]({{ site.baseurl }}/test/parameterized-tests/) and [fakes]({{ site.baseurl }}/test/test-doubles/); it produces the fast unit layer of the [test strategy]({{ site.baseurl }}/test/test-strategy/). For existing code, see [testing legacy code]({{ site.baseurl }}/test/legacy-code/).

**Where it shows up.** Pricing and rules engines, parsers and validators, bug fixes (write the failing test first), pair programming and kata practice.

</details>

## The idea

1. **Red:** write one small test for the next behaviour; run it; see it fail for the right reason.
2. **Green:** write the simplest code that passes (even hard-coding), then generalise as more examples arrive.
3. **Refactor:** remove duplication, improve names and structure; tests stay green.
4. Repeat, in steps of a few minutes.

Practical habits:

- **Start with the simplest interesting case**, then edge cases.
- **For bugs**, always reproduce with a failing test first.
- **Test behaviour through public interfaces**, so refactoring doesn't break tests.
- **Use it where it pays**: domain logic, algorithms, rules. Spike first, then TDD, for unknown territory.

## In code

```java
// cycle 1, red: the simplest case
@Test void noDiscountForSmallRegularOrders() {
    assertThat(policy.discountPercent(REGULAR, new BigDecimal("20.00"))).isZero();
}
// green: return 0;

// cycle 2, red: the rule appears
@Test void fivePercentFromFiftyForRegular() {
    assertThat(policy.discountPercent(REGULAR, new BigDecimal("50.00"))).isEqualTo(5);
}
// green:
int discountPercent(Tier tier, BigDecimal amount) {
    return amount.compareTo(new BigDecimal("50.00")) >= 0 ? 5 : 0;
}

// cycle 3, red: tiers matter
@Test void goldAlwaysGetsAtLeastFive() {
    assertThat(policy.discountPercent(GOLD, new BigDecimal("10.00"))).isEqualTo(5);
}
// green, then refactor into a rule table once the pattern is clear:
private static final Map<Tier, List<Rule>> RULES = Map.of(
    REGULAR,  List.of(new Rule("50.00", 5)),
    GOLD,     List.of(new Rule("0.00", 5), new Rule("50.00", 10)),
    PLATINUM, List.of(new Rule("0.00", 15)));
```

## Pitfalls & production gotchas

- **Big leaps**: writing many tests or lots of code at once, losing the feedback loop.
- **Skipping refactor**, accumulating messy code that "passes".
- **Testing private methods** or internals, coupling tests to implementation.
- **Dogma**: forcing TDD on UI layout or one-off scripts where it adds little.

## Interview angle

> **Describe the TDD cycle.** Write a failing test, write the minimal code to pass it, refactor while keeping tests green, and repeat in small steps.
>
> **What are the benefits of TDD beyond test coverage?** It drives design from the caller's perspective, keeps units small and decoupled, and gives fast feedback.
>
> **How do you fix a bug with TDD?** Write a test that reproduces it and fails, fix the code, and keep the test as a regression guard.

## My notes

<p class="empty">Nothing here yet.</p>
