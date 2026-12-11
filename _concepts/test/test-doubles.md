---
layout: concept
track: test
n: 6
slug: test-doubles
title: "Test Doubles: Fakes, Stubs, Mocks & When Not to Mock"
gist: "Choose the lightest double that keeps tests fast and honest: often a real object or an in-memory fake beats a mock."
layers: [service, repository]
permalink: /test/test-doubles/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Mock" is used loosely for any stand-in object, but there are several kinds of **test doubles**, and choosing well makes tests both simpler and more meaningful. A **stub** returns canned answers. A **mock** also verifies calls. A **fake** is a working, simplified implementation, like an in-memory repository or a fake clock. A **spy** wraps a real object.

Mocks tie tests to *how* code does something; fakes and real objects let tests focus on *what* it achieves. A codebase with well-designed fakes for its boundaries (payment gateway, email, time) tends to have tests that read like specifications and survive refactoring.

**Words you'll meet below**

- **Test double**: any object standing in for a real dependency in a test.
- **Dummy**: passed but never used.
- **Stub**: returns predefined answers.
- **Spy**: a real object that also records calls.
- **Mock**: pre-programmed with expectations it verifies.
- **Fake**: a working lightweight implementation (in-memory store, fake SMTP server).
- **Port / adapter**: an interface your domain owns and its implementation for a technology.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The vocabulary comes from Gerard Meszaros' *xUnit Test Patterns*; Martin Fowler's "Mocks Aren't Stubs" discusses the trade-offs. Hexagonal architecture (ports and adapters) makes doubles natural: the domain depends on ports; tests plug in fakes, production plugs in real adapters.

**In this track.** Mockito covers [mocks and stubs]({{ site.baseurl }}/test/mockito/); [Testcontainers]({{ site.baseurl }}/test/testcontainers/) often replaces in-memory fakes for databases; [WireMock]({{ site.baseurl }}/test/http-mocking/) is a fake HTTP server; controlling [time and randomness]({{ site.baseurl }}/test/time-and-randomness/) uses fake clocks.

**Where it shows up.** Domain service tests, the debate "H2 or a real database?", `InMemoryOrderRepository` classes in test sources, and fake email senders in local development.

</details>

## The idea

Order of preference for a collaborator in a unit test:

1. **The real thing**, if it's fast and deterministic (value objects, domain services, mappers).
2. **A fake**, for boundaries you own an interface for (repository port, notification sender, clock).
3. **A stub**, when you just need a canned answer.
4. **A mock with verification**, for side effects you must assert on and can't observe otherwise.

Also:

- **Don't fake the database with H2** for repository tests; SQL dialects differ. Use a real PostgreSQL in a container.
- **Share fakes** across tests (in `src/test`), and test the fake against the same contract tests as the real adapter.

## In code

```java
// a port owned by the domain
public interface Notifier { void send(Notification n); }

// fake for tests: records what was sent
public class FakeNotifier implements Notifier {
    private final List<Notification> sent = new ArrayList<>();
    @Override public void send(Notification n) { sent.add(n); }
    public List<Notification> sent() { return List.copyOf(sent); }
}

// in-memory fake repository behind a domain port
public class InMemoryCarts implements Carts {
    private final Map<String, Cart> store = new HashMap<>();
    public Optional<Cart> find(String id) { return Optional.ofNullable(store.get(id)); }
    public void save(Cart c) { store.put(c.id(), c); }
}

@Test
void abandonedCartReminderIsSentOnce() {
    var notifier = new FakeNotifier();
    var carts = new InMemoryCarts();
    var clock = new MutableClock(Instant.parse("2026-12-10T10:00:00Z"));
    carts.save(Cart.withItem("cart-1", "c-42", "TEA-001", clock.instant()));
    var job = new AbandonedCartJob(carts, notifier, clock);

    clock.advance(Duration.ofHours(25));
    job.run(); job.run();

    assertThat(notifier.sent()).singleElement()
        .extracting(Notification::template).isEqualTo("abandoned-cart");
}
```

## Pitfalls & production gotchas

- **Fakes that drift** from real behaviour (the fake accepts duplicates the real DB rejects); run shared contract tests on both.
- **H2 "in PostgreSQL mode"** passing tests that fail on real PostgreSQL.
- **Mocks returning mocks**, a sign of a design that needs a clearer boundary.
- **Spies on the class under test**, hiding design problems.

## Interview angle

> **What's the difference between a fake and a mock?** A fake is a working simplified implementation; a mock is programmed with expectations and verifies interactions.
>
> **Why might you prefer fakes over mocks?** Tests assert on outcomes rather than call sequences, read more clearly, and survive refactoring.
>
> **Should you use H2 to test PostgreSQL repositories?** Preferably not; dialect differences hide bugs. Use the real database in a container.

## My notes

<p class="empty">Nothing here yet.</p>
