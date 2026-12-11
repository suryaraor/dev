---
layout: concept
track: boot
n: 10
slug: rest-controllers
title: "REST Controllers & Content Negotiation"
gist: "Map HTTP methods and paths to handler methods, bind inputs, and return representations with the right status codes."
layers: [controller]
permalink: /boot/rest-controllers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **REST controller** is the class that turns HTTP into method calls. Each method says which HTTP verb and path it handles (`GET /orders/{id}`), which inputs it expects (path variables, query parameters, a JSON body), and what it returns.

Spring converts the JSON body into a Java object for you and converts your return value back into JSON. Your job is to pick sensible URLs, the right HTTP verbs and the right status codes, and to keep business logic out of the controller.

**Words you'll meet below**

- **Endpoint**: one URL and HTTP method combination, such as `POST /orders`.
- **Path variable / query parameter**: `{id}` inside the path / `?page=2` after it.
- **Request body**: the JSON sent with `POST` or `PUT`, bound with `@RequestBody`.
- **DTO**: data transfer object, a class shaped for the API rather than the database.
- **`ResponseEntity`**: a return type that lets you set the status code and headers.
- **Content negotiation**: choosing the response format from the client's `Accept` header.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** REST (Roy Fielding, 2000) treats the web as resources addressed by URLs and manipulated with a few standard verbs. JSON over HTTP became the default way services talk, alongside gRPC for internal high-throughput calls and GraphQL for flexible client queries. Good API design is a track of its own on the roadmap.

**In this track.** Controllers are what the [DispatcherServlet]({{ site.baseurl }}/boot/dispatcher-servlet/) calls. Their inputs are checked by [Bean Validation]({{ site.baseurl }}/boot/validation/), their errors are shaped by [`@ControllerAdvice`]({{ site.baseurl }}/boot/exception-handling/), and they should return [DTO projections]({{ site.baseurl }}/jpa/projections/), not entities.

**Where it shows up.** Every backend that serves a frontend (Vue, React, mobile) or another service. The controller's contract is what the frontend team codes against, usually documented with OpenAPI.

</details>

## The idea

- **Verbs:** `GET` reads (safe, idempotent), `POST` creates, `PUT` replaces (idempotent), `PATCH` partially updates, `DELETE` removes (idempotent).
- **Status codes:** `200 OK`, `201 Created` with a `Location` header, `204 No Content`, `400` bad input, `404` not found, `409` conflict, `422` failed business rule.
- **Thin controllers:** bind, validate, call one service method, map the result. No transactions, no repository calls.
- **DTOs in, DTOs out.** Java records are ideal.

## In code

```java
@RestController
@RequestMapping("/api/orders")
class OrderController {
    private final OrderService service;
    OrderController(OrderService service) { this.service = service; }

    @GetMapping("/{id}")
    OrderView get(@PathVariable long id) { return service.view(id); }

    @GetMapping
    Page<OrderSummary> list(@RequestParam(defaultValue = "OPEN") Status status, Pageable pageable) {
        return service.search(status, pageable);
    }

    @PostMapping
    ResponseEntity<OrderView> create(@Valid @RequestBody CreateOrder cmd, UriComponentsBuilder uri) {
        OrderView created = service.create(cmd);
        return ResponseEntity.created(uri.path("/api/orders/{id}").build(created.id())).body(created);
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void cancel(@PathVariable long id) { service.cancel(id); }
}

record CreateOrder(@NotNull Long customerId, @NotEmpty List<@Valid Line> lines) { }
```

## Pitfalls & production gotchas

- **Returning JPA entities.** Lazy associations explode during serialization, bidirectional links recurse forever, and every new column leaks into the API. Return DTOs.
- **Mass assignment.** Binding a request straight onto an entity lets a client set `role` or `price`. DTOs prevent it.
- **Always 200.** Returning `200` with `{"error": ...}` breaks clients, caches and monitoring. Use real status codes.
- **Unbounded lists.** A `GET /orders` without paging works in test and times out in production. Page everything (see [pagination]({{ site.baseurl }}/jpa/pagination/)).
- **Spring Data `Page` as the API shape** exposes internal fields; Boot 3.3+ can serialize it as a stable `PagedModel` with `@EnableSpringDataWebSupport(pageSerializationMode = VIA_DTO)`.

## Interview angle

> **`PUT` vs `PATCH`?** `PUT` replaces the whole resource and is idempotent; `PATCH` changes part of it and need not be.
>
> **`@Controller` vs `@RestController`?** `@RestController` adds `@ResponseBody`, so return values are written to the body instead of being treated as view names.
>
> **Why not expose entities directly?** Coupling, lazy-loading errors, recursion, over-posting and leaking internal fields.

## My notes

<p class="empty">Nothing here yet.</p>
