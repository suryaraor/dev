---
layout: concept
track: test
n: 5
slug: mockito
title: "Mockito: Mocks, Stubs & Verification"
gist: "Replace collaborators with programmable fakes to test a class in isolation, stub what they return, and verify important interactions."
layers: [service]
permalink: /test/mockito/
---

<div class="intro" markdown="1">

**New to this? Start here.**

To unit-test a service that calls a payment gateway, you don't want to charge a real card. **Mockito** creates **mocks**: objects that implement the same interface as the real collaborator but do nothing unless told. You **stub** them ("when `charge` is called, return this receipt") and **verify** interactions ("`charge` was called once with this amount").

Used well, mocks isolate the logic you're testing from slow or external dependencies. Used badly, they produce tests that re-state the implementation line by line and break whenever it changes, while proving nothing about real behaviour. Knowing when *not* to mock is as important as knowing the API.

**Words you'll meet below**

- **Mock**: a generated object whose behaviour you program and whose calls you can verify.
- **Stub**: programming a return value or exception (`when(...).thenReturn(...)`).
- **Verify**: asserting a call happened (`verify(mock).method(args)`).
- **Spy**: a partial mock wrapping a real object.
- **Argument matcher / captor**: flexible matching of arguments / capturing them for assertions.
- **Strict stubs**: Mockito failing on unused or mismatched stubs.
- **`@MockitoBean`**: Spring's annotation to replace a bean with a mock in a test context.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Mockito is the most used Java mocking library. The "London" (mockist) and "Chicago" (classicist) schools of TDD disagree on how much to mock; most teams land in between: mock at architectural boundaries (external systems), use real objects inside the domain.

**In this track.** See [test doubles]({{ site.baseurl }}/test/test-doubles/) for when to use fakes instead, [HTTP mocking]({{ site.baseurl }}/test/http-mocking/) for external APIs, and [Spring tests]({{ site.baseurl }}/test/spring-boot-tests/) for `@MockitoBean`. Mockito runs as a [JUnit]({{ site.baseurl }}/test/junit5/) extension.

**Where it shows up.** Service-layer unit tests, `@WebMvcTest` slices mocking services, and over-mocked test suites that resist refactoring.

</details>

## The idea

- **Mock what you don't own or can't run cheaply**: payment gateways, email senders, other services' clients.
- **Don't mock value objects, entities, or simple collaborators** you can just construct.
- **Stub queries, verify commands**: assert on returned results for queries; verify calls only for side effects that matter (an email sent, an event published).
- **Strict stubs** (default with `MockitoExtension`) catch unused stubs and argument mismatches.
- **Captors** to inspect complex arguments, then assert with AssertJ.
- **Prefer constructor injection** in production code, so tests can pass mocks without reflection.

## In code

```java
@ExtendWith(MockitoExtension.class)
class CheckoutServiceTest {
    @Mock PaymentGateway payments;
    @Mock OrderRepository orders;
    @Mock ApplicationEventPublisher events;
    @InjectMocks CheckoutService checkout;

    @Test
    void chargesAndPublishesOnSuccess() {
        Order order = TestOrders.openWithTotal("29.00");
        when(orders.findById(order.id())).thenReturn(Optional.of(order));
        when(payments.charge(any(ChargeRequest.class))).thenReturn(new Receipt("rcpt_1", Status.APPROVED));

        CheckoutResult result = checkout.pay(order.id(), "card_tok_1");

        assertThat(result.status()).isEqualTo(Status.APPROVED);
        ArgumentCaptor<ChargeRequest> charge = ArgumentCaptor.forClass(ChargeRequest.class);
        verify(payments).charge(charge.capture());
        assertThat(charge.getValue().amount()).isEqualByComparingTo("29.00");
        verify(events).publishEvent(any(OrderPaid.class));
    }

    @Test
    void declinedPaymentPublishesNothing() {
        Order order = TestOrders.openWithTotal("29.00");
        when(orders.findById(order.id())).thenReturn(Optional.of(order));
        when(payments.charge(any())).thenReturn(new Receipt("rcpt_2", Status.DECLINED));

        assertThat(checkout.pay(order.id(), "card_tok_1").status()).isEqualTo(Status.DECLINED);
        verifyNoInteractions(events);
    }
}
```

## Pitfalls & production gotchas

- **Mocking everything**, so tests verify the implementation's call sequence and break on any refactor.
- **Mocking the repository in tests of query logic**: the SQL is never tested.
- **`any()` everywhere**, accepting wrong arguments.
- **Mocking types you don't own** deeply (chains of `when(a.getB().getC())`), a sign the design or test level is wrong.
- **Static and final mocking** (possible with `mockito-inline`, the default in Mockito 5) used to avoid fixing hard-to-test design.

## Interview angle

> **Mock vs stub?** A stub provides canned answers; a mock also records interactions so you can verify them. Mockito objects can do both.
>
> **What should you mock?** External or expensive collaborators at boundaries, such as payment gateways and other services; not value objects or simple domain classes.
>
> **When should you use `verify`?** For important side effects (a command was sent); for queries, assert on the returned result instead.

## My notes

<p class="empty">Nothing here yet.</p>
