---
layout: concept
track: test
n: 3
slug: parameterized-tests
title: "Parameterised Tests"
gist: "Run one test logic over a table of inputs and expected outputs, so business rules are tested case by case without copy-paste."
layers: [service]
permalink: /test/parameterized-tests/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Business rules often come as tables: discount by customer tier and order size, shipping cost by weight and zone, validation for dozens of input formats. Writing a separate test method for each row is tedious; looping inside one test hides which case failed.

**Parameterised tests** run the same test method once per row of data, each reported separately. JUnit 5 provides several sources: inline CSV, enum values, method-provided arguments, and CSV files. A rule table in a parameterised test often doubles as documentation that a product owner can read.

**Words you'll meet below**

- **`@ParameterizedTest`**: a test run once per set of arguments.
- **`@CsvSource` / `@CsvFileSource`**: inline or file-based rows.
- **`@ValueSource` / `@EnumSource`**: single values / enum constants.
- **`@MethodSource`**: arguments from a factory method, for complex objects.
- **`ArgumentsAccessor` / aggregators**: combining columns into objects.
- **Boundary values**: inputs at the edges of a rule (0, 1, limit, limit + 1).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Table-driven tests are idiomatic in many languages (Go's test tables, pytest's parametrize). Property-based testing (jqwik in Java) goes further, generating many random inputs to check general properties.

**In this track.** Builds on [JUnit 5]({{ site.baseurl }}/test/junit5/) with [AssertJ]({{ site.baseurl }}/test/assertj/) assertions; good for [domain rules]({{ site.baseurl }}/test/test-strategy/) and validation. Test data techniques are in [test data]({{ site.baseurl }}/test/test-data/).

**Where it shows up.** Pricing, tax and discount rules; validators; parsers; state machines; and mappers with many edge cases.

</details>

## The idea

- **One row per business case**, including boundaries and invalid inputs.
- **Readable names**: `name = "{index}: {0} items for {1} -> {2}"`.
- **`@CsvSource` with text blocks** for readable tables.
- **`@MethodSource`** when arguments are objects (orders, customers).
- **Null and empty**: `@NullAndEmptySource` for validators.
- **Property-based testing** (jqwik) for invariants that should hold for all inputs (for example, a discount is never negative).

## In code

```java
@ParameterizedTest(name = "{0} customer, {1} order -> {2}% discount")
@CsvSource(textBlock = """
    REGULAR,   49.99,  0
    REGULAR,   50.00,  5
    GOLD,      10.00,  5
    GOLD,      50.00, 10
    PLATINUM,   0.01, 15
    """)
void discountByTierAndAmount(Tier tier, BigDecimal amount, int expectedPercent) {
    assertThat(policy.discountPercent(tier, amount)).isEqualTo(expectedPercent);
}

@ParameterizedTest
@NullAndEmptySource
@ValueSource(strings = { " ", "abc", "1234", "123456", "12a45" })
void rejectsInvalidZip(String zip) {
    assertThat(ZipCode.isValid(zip)).isFalse();
}

@ParameterizedTest
@MethodSource("transitions")
void stateMachine(OrderStatus from, OrderAction action, OrderStatus expected) {
    assertThat(OrderStateMachine.next(from, action)).isEqualTo(expected);
}
static Stream<Arguments> transitions() {
    return Stream.of(
        arguments(OPEN, PAY, PAID),
        arguments(PAID, SHIP, SHIPPED),
        arguments(OPEN, CANCEL, CANCELLED));
}
```

## Pitfalls & production gotchas

- **Logic in the test** (computing expected values with the same formula as production), which proves nothing.
- **Giant tables mixing unrelated rules**; split by rule.
- **Missing boundaries**, testing only comfortable middle values.
- **Unclear names**, so a failure report says "[3]" with no context.

## Interview angle

> **When would you use a parameterised test?** When the same behaviour must hold across many input-output cases, such as business rules, validators and parsers.
>
> **Which argument sources does JUnit 5 offer?** Value, enum, CSV (inline or file), method and arguments sources, plus null and empty sources.
>
> **What is property-based testing?** Generating many random inputs to check that general properties always hold, rather than listing examples.

## My notes

<p class="empty">Nothing here yet.</p>
