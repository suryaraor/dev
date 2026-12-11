---
layout: concept
track: test
n: 9
slug: web-layer-tests
title: "Testing Controllers with MockMvc & @WebMvcTest"
gist: "Test request mapping, validation, JSON, status codes, error responses and security rules without starting a server or touching the database."
layers: [filter, controller]
permalink: /test/web-layer-tests/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A controller's correctness is mostly about the HTTP contract: does `POST /api/orders` with this JSON return 201 and a `Location` header? Does a missing field produce a 400 Problem Details response with the right field error? Does a customer get 403 on an admin endpoint? These are exactly the things that break silently when someone renames a DTO field.

**`@WebMvcTest`** starts only the web layer (controllers, advice, filters, security, Jackson) and **MockMvc** sends requests through the full Spring MVC machinery without a real server. Services are replaced with mocks or fakes. Tests run in hundreds of milliseconds and pin down the API contract precisely.

**Words you'll meet below**

- **`@WebMvcTest`**: a test slice loading only MVC components for the given controller(s).
- **MockMvc**: performs requests against the dispatcher servlet in-process.
- **`MockMvcTester`**: AssertJ-style MockMvc API (Spring Framework 6.2).
- **JSON path**: expressions to assert on response JSON (`$.lines[0].sku`).
- **`@JsonTest`**: a slice for testing Jackson serialisation alone.
- **spring-security-test**: `jwt()`, `@WithMockUser`, `csrf()` request post-processors.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Testing controllers in-process (rather than through a running server) is fast and precise; full HTTP tests with `RANDOM_PORT` remain useful for a few end-to-end paths. REST Assured and WebTestClient are alternative fluent HTTP test APIs.

**In this track.** It's one of Spring Boot's [test slices]({{ site.baseurl }}/boot/testing-slices/), complements [full integration tests]({{ site.baseurl }}/test/spring-boot-tests/), mocks services with [Mockito]({{ site.baseurl }}/test/mockito/), and checks the [API contract]({{ site.baseurl }}/api/status-codes/) and [error format]({{ site.baseurl }}/api/error-contracts/). Security cases follow [security testing]({{ site.baseurl }}/sec/security-testing/).

**Where it shows up.** `*ControllerTest` classes, API regressions caught before review, and documentation snippets (Spring REST Docs generates docs from these tests).

</details>

## The idea

- **Test the contract, not the service**: request parsing, validation, status codes, headers, response JSON, error format, security.
- **Mock the service** with `@MockitoBean` (or provide a fake via `@Import`).
- **Assert JSON** with JSON path or by comparing to an expected document (lenient mode).
- **Cover error paths**: invalid input, not found, conflicts, unauthorised.
- **Include security config** with `@Import(SecurityConfig.class)` so rules are tested, not bypassed.
- **`@JsonTest`** for tricky serialisation (dates, money, polymorphism).

## In code

```java
@WebMvcTest(OrderController.class)
@Import(SecurityConfig.class)
class OrderControllerTest {
    @Autowired MockMvcTester mvc;
    @MockitoBean OrderService orders;

    @Test
    void createsOrder() {
        when(orders.place(any())).thenReturn(new OrderView("981", "OPEN", new Money("29.00", "USD"), List.of()));

        assertThat(mvc.post().uri("/api/orders")
                .with(jwt().authorities(new SimpleGrantedAuthority("SCOPE_orders.write")))
                .contentType(MediaType.APPLICATION_JSON)
                .content("""
                    {"lines":[{"sku":"TEA-001","qty":2}],"shippingAddressId":"addr-1"}"""))
            .hasStatus(HttpStatus.CREATED)
            .hasHeader("Location", "/api/orders/981")
            .bodyJson().extractingPath("$.total.amount").isEqualTo("29.00");
    }

    @Test
    void rejectsZeroQuantityWithProblemDetails() {
        assertThat(mvc.post().uri("/api/orders")
                .with(jwt().authorities(new SimpleGrantedAuthority("SCOPE_orders.write")))
                .contentType(MediaType.APPLICATION_JSON)
                .content("""
                    {"lines":[{"sku":"TEA-001","qty":0}],"shippingAddressId":"addr-1"}"""))
            .hasStatus(HttpStatus.BAD_REQUEST)
            .hasContentType(MediaType.APPLICATION_PROBLEM_JSON)
            .bodyJson().extractingPath("$.errors[0].pointer").isEqualTo("/lines/0/qty");
        verifyNoInteractions(orders);
    }

    @Test
    void readOnlyScopeCannotCreate() {
        assertThat(mvc.post().uri("/api/orders")
                .with(jwt().authorities(new SimpleGrantedAuthority("SCOPE_orders.read")))
                .contentType(MediaType.APPLICATION_JSON).content("{}"))
            .hasStatus(HttpStatus.FORBIDDEN);
    }
}
```

## Pitfalls & production gotchas

- **Testing service logic** through controller tests with elaborate mocks.
- **`addFilters = false`** (disabling security) and never testing access rules.
- **Only happy paths**, leaving the error contract untested.
- **Asserting whole JSON strings strictly**, breaking on harmless field additions.

## Interview angle

> **What does `@WebMvcTest` load?** Only the web layer: controllers, controller advice, converters, filters and security configuration, not services or repositories.
>
> **What should controller tests verify?** The HTTP contract: mapping, validation, status codes, headers, response JSON, error format and access rules.
>
> **MockMvc vs a `RANDOM_PORT` test?** MockMvc runs requests in-process through Spring MVC (fast, no server); `RANDOM_PORT` starts a real server for full HTTP round trips.

## My notes

<p class="empty">Nothing here yet.</p>
