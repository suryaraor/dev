---
layout: concept
track: java
n: 18
slug: bigdecimal
title: "BigDecimal & Money"
gist: "Never use double for money; BigDecimal gives exact decimal arithmetic, if you control scale and rounding."
layers: [service, repository]
permalink: /java/bigdecimal/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Try `0.1 + 0.2` in Java and you get `0.30000000000000004`. `double` stores numbers in binary, and most decimal fractions (like 0.1) can't be represented exactly. For physics simulations that's fine; for invoices it's a bug that auditors find.

**`BigDecimal`** stores decimal numbers exactly: an integer value plus a **scale** (how many digits after the decimal point). It's slower and more verbose than `double`, and you must say how to round when a result doesn't fit, but it's the right type for money, quantities with fixed precision and anything that must add up to the cent.

**Words you'll meet below**

- **Floating point**: binary approximation used by `float` and `double`.
- **Scale**: the number of digits after the decimal point (`12.50` has scale 2).
- **Precision**: the total number of significant digits.
- **`RoundingMode`**: how to round, such as `HALF_UP`, `HALF_EVEN` (banker's rounding) or `DOWN`.
- **`MathContext`**: a precision plus rounding mode for operations like division.
- **Minor units**: an amount stored as an integer number of cents.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Exact decimal arithmetic matters in every financial system; databases have `NUMERIC`/`DECIMAL`, Python has `decimal`, C# has a `decimal` type. Some systems store money as integer minor units (cents) instead. Either way, rounding rules are business and legal decisions, not technical ones.

**In this track.** `BigDecimal` is [immutable]({{ site.baseurl }}/java/immutability/), which is why `a.add(b)` returns a new value. A money [record]({{ site.baseurl }}/java/records/) that pairs it with a currency is a classic value object. Its `equals` has a famous trap covered in [equals & hashCode]({{ site.baseurl }}/java/equals-hashcode/).

**Where it shows up.** Prices, totals, tax, interest and exchange rates in entities (map to `numeric(19,4)`), JSON payloads (send as strings to avoid JavaScript float issues), and reconciliation reports that are off by a cent.

</details>

## The idea

- Create from **strings** (`new BigDecimal("0.10")`) or `BigDecimal.valueOf(double)`; `new BigDecimal(0.1)` captures the binary error exactly.
- **Division** must specify scale and rounding (`divide(x, 2, RoundingMode.HALF_EVEN)`), or it throws `ArithmeticException` for non-terminating results.
- **Compare with `compareTo`**, not `equals` (`2.0` and `2.00` differ in scale).
- **Round once, at defined points** (per line, per invoice) according to business rules, not after every operation.
- Allocate remainders deliberately: splitting 100.00 three ways gives 33.34 + 33.33 + 33.33.

## In code

```java
BigDecimal price = new BigDecimal("19.99");
BigDecimal qty = BigDecimal.valueOf(3);
BigDecimal subtotal = price.multiply(qty);                                  // 59.97
BigDecimal tax = subtotal.multiply(new BigDecimal("0.0825"))
                         .setScale(2, RoundingMode.HALF_UP);                 // 4.95
BigDecimal total = subtotal.add(tax);                                       // 64.92

new BigDecimal("2.0").equals(new BigDecimal("2.00"));        // false
new BigDecimal("2.0").compareTo(new BigDecimal("2.00")) == 0; // true

List<BigDecimal> split(BigDecimal amount, int parts) {
    BigDecimal base = amount.divide(BigDecimal.valueOf(parts), 2, RoundingMode.DOWN);
    BigDecimal remainder = amount.subtract(base.multiply(BigDecimal.valueOf(parts)));
    List<BigDecimal> out = new ArrayList<>(Collections.nCopies(parts, base));
    for (int i = 0; remainder.signum() > 0; i++, remainder = remainder.subtract(new BigDecimal("0.01")))
        out.set(i, out.get(i).add(new BigDecimal("0.01")));                  // hand out the leftover cents
    return out;
}
```

```java
@Column(precision = 19, scale = 4)
private BigDecimal amount;
```

## Pitfalls & production gotchas

- **`double` for money** anywhere in the chain (including JSON parsing into `double`) reintroduces errors.
- **`new BigDecimal(0.1)`** is 0.1000000000000000055511151231257827...; use the string constructor.
- **Unbounded division** throws; always pass scale and rounding.
- **`BigDecimal` as a map key or in a `HashSet`** treats `1.0` and `1.00` as different.
- **Currency mixing.** Adding USD to EUR is a type error your code should catch; wrap amounts in a `Money` type with a currency.
- **JSON numbers.** JavaScript clients parse numbers as doubles; send amounts as strings if precision matters.

## Interview angle

> **Why not use `double` for currency?** Binary floating point can't represent most decimal fractions exactly, so sums drift by fractions of a cent.
>
> **Why does `BigDecimal.equals` surprise people?** It compares scale too; use `compareTo` for numeric equality.
>
> **What's banker's rounding?** `HALF_EVEN`: round ties to the nearest even digit, which avoids systematic upward bias over many operations.

## My notes

<p class="empty">Nothing here yet.</p>
