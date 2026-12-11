---
layout: concept
track: test
n: 14
slug: test-data
title: "Test Data: Builders, Fixtures & Object Mothers"
gist: "Create test objects with sensible defaults and only the relevant details visible, so each test shows what matters."
layers: [service, repository]
permalink: /test/test-data/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A test that needs an order often has to construct a customer, an address, three lines and a payment, thirty lines of setup before the one assertion that matters. Worse, most of those details are irrelevant, so readers can't tell which ones affect the outcome. And when the `Order` constructor changes, two hundred tests break.

**Test data builders** fix this. A builder creates a valid object with sensible defaults; each test overrides only what's relevant: `anOrder().withStatus(SHIPPED).build()`. The test reads as a specification, setup stays short, and constructor changes are absorbed in one place.

**Words you'll meet below**

- **Test data builder**: a fluent builder with valid defaults for tests.
- **Object mother**: a factory of named, ready-made objects (`TestOrders.shipped()`).
- **Fixture**: the fixed state a test runs against (objects, database rows).
- **Shared fixture**: data set up once for many tests (risky if mutable).
- **Instancio / Easy Random**: libraries generating populated objects automatically.
- **SQL fixtures**: `@Sql` scripts loading database rows.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Test data builders were described by Nat Pryce and Steve Freeman (*Growing Object-Oriented Software, Guided by Tests*). Object mothers are older (ThoughtWorks, early 2000s). Both aim at the same goal: readable tests that only state what matters.

**In this track.** Builders feed [unit tests]({{ site.baseurl }}/test/junit5/), [parameterised tests]({{ site.baseurl }}/test/parameterized-tests/) and [repository tests]({{ site.baseurl }}/test/data-layer-tests/); unique, isolated data per test prevents [flaky tests]({{ site.baseurl }}/test/flaky-tests/). Java [records]({{ site.baseurl }}/java/records/) make simple builders easy.

**Where it shows up.** `TestData`, `Builders` and `Fixtures` classes in test sources, `@Sql` files, and long tests where nobody knows which line of setup matters.

</details>

## The idea

- **Valid defaults**: `build()` with no customisation returns a valid object.
- **Override only what the test is about**, so the relevant detail is visible.
- **Unique values** (ids, emails) generated per call, so tests don't collide in a shared database.
- **Object mothers** for common named states (`paidOrder()`), built on builders.
- **Avoid big shared fixtures** (one SQL file for the whole suite) that everyone depends on and nobody can change.
- **Random-but-valid generators** (Instancio) for irrelevant fields; fix a seed for reproducibility.

## In code

```java
public final class OrderBuilder {
    private static final AtomicLong SEQ = new AtomicLong();
    private String id = "ord-" + SEQ.incrementAndGet();
    private String customerId = "c-" + SEQ.get();
    private OrderStatus status = OrderStatus.OPEN;
    private final List<Line> lines = new ArrayList<>(List.of(new Line("TEA-001", 1, new BigDecimal("8.50"))));
    private Instant createdAt = Instant.parse("2026-12-10T10:00:00Z");

    public static OrderBuilder anOrder() { return new OrderBuilder(); }
    public OrderBuilder status(OrderStatus s) { this.status = s; return this; }
    public OrderBuilder customer(String id) { this.customerId = id; return this; }
    public OrderBuilder noLines() { lines.clear(); return this; }
    public OrderBuilder line(String sku, int qty, String price) { lines.add(new Line(sku, qty, new BigDecimal(price))); return this; }
    public OrderBuilder createdAt(String iso) { this.createdAt = Instant.parse(iso); return this; }
    public Order build() { return Order.restore(id, customerId, status, lines, createdAt); }
}

// object mother on top
public final class TestOrders {
    public static Order shipped() { return anOrder().status(SHIPPED).build(); }
    public static Order openWithTotal(String total) { return anOrder().noLines().line("X-1", 1, total).build(); }
}

// tests show only what matters
@Test void shippedOrdersCannotBeCancelled() {
    assertThatThrownBy(TestOrders.shipped()::cancel).isInstanceOf(IllegalStateException.class);
}
@Test void emptyOrdersCannotBePaid() {
    assertThatThrownBy(() -> anOrder().noLines().build().pay(ZERO)).hasMessageContaining("no lines");
}
```

## Pitfalls & production gotchas

- **Defaults that matter secretly**: a test passes only because of a default nobody sees; override explicitly when it matters.
- **Builders that bypass invariants** so tests create objects production never could.
- **Giant shared SQL fixtures** creating hidden coupling between tests.
- **Hard-coded ids and emails** colliding across tests sharing a database.

## Interview angle

> **What is a test data builder?** A builder that creates valid test objects with defaults, letting each test override only the relevant fields.
>
> **Builder vs object mother?** An object mother returns named, ready-made objects; builders allow fine-grained variation. They combine well.
>
> **How do you avoid test data collisions in a shared database?** Generate unique ids and values per test, and clean up between tests.

## My notes

<p class="empty">Nothing here yet.</p>
