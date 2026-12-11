---
layout: concept
track: boot
n: 12
slug: exception-handling
title: "Exception Handling with @ControllerAdvice & ProblemDetail"
gist: "Turn exceptions into consistent, documented HTTP error responses in one place."
layers: [controller]
permalink: /boot/exception-handling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Things go wrong: an order doesn't exist, a payment is declined, input is invalid, the database is down. If each controller method catches and formats its own errors, the API ends up with a dozen different error shapes.

Spring lets you handle exceptions **centrally**. Your service just throws a meaningful exception like `OrderNotFoundException`. A single class marked `@RestControllerAdvice` catches it on the way out and turns it into the right status code and a standard error body called a **ProblemDetail**.

**Words you'll meet below**

- **`@RestControllerAdvice`**: a class whose handlers apply to all controllers.
- **`@ExceptionHandler`**: a method that handles one or more exception types.
- **ProblemDetail**: Spring's type for the standard error format of RFC 9457 (formerly RFC 7807).
- **`ErrorResponseException`**: a Spring exception that already carries a status and a ProblemDetail.
- **Domain exception**: an exception that names a business failure, such as `InsufficientFundsException`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Consistent errors are part of an API's contract. RFC 9457 "Problem Details for HTTP APIs" standardises the JSON shape (`type`, `title`, `status`, `detail`, `instance`) so clients and API gateways can handle errors generically. The same centralising idea appears as error middleware in Express and exception filters in NestJS.

**In this track.** It is the last stage of the [request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/), catching failures from [validation]({{ site.baseurl }}/boot/validation/), [controllers]({{ site.baseurl }}/boot/rest-controllers/) and services. Exceptions that escape a [`@Transactional`]({{ site.baseurl }}/boot/transactional/) method have already triggered the rollback by the time they get here.

**Where it shows up.** Frontend error messages, API documentation, and incident response: a consistent error body with a trace id is the difference between a five-minute and a five-hour investigation (see [Actuator]({{ site.baseurl }}/boot/actuator/)).

</details>

## The idea

- Services throw **domain exceptions**; they know nothing about HTTP.
- One `@RestControllerAdvice` maps them to statuses. Extending `ResponseEntityExceptionHandler` gives you ProblemDetail responses for all of Spring MVC's own exceptions too.
- `spring.mvc.problemdetails.enabled=true` turns on ProblemDetail bodies for Spring's built-in errors.
- **Never leak** stack traces, SQL or class names to clients. Log them server-side with a correlation id, and return the id.

## In code

```java
public class OrderNotFoundException extends RuntimeException {
    public OrderNotFoundException(long id) { super("Order " + id + " not found"); }
}

@RestControllerAdvice
class ApiErrors extends ResponseEntityExceptionHandler {

    @ExceptionHandler(OrderNotFoundException.class)
    ProblemDetail notFound(OrderNotFoundException ex) {
        ProblemDetail pd = ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, ex.getMessage());
        pd.setType(URI.create("https://api.acme.com/problems/order-not-found"));
        return pd;
    }

    @ExceptionHandler(InsufficientFundsException.class)
    ProblemDetail declined(InsufficientFundsException ex) {
        ProblemDetail pd = ProblemDetail.forStatus(HttpStatus.UNPROCESSABLE_ENTITY);
        pd.setTitle("Payment declined");
        pd.setProperty("balance", ex.balance());
        return pd;
    }

    @ExceptionHandler(Exception.class)
    ProblemDetail unexpected(Exception ex) {
        log.error("Unhandled error", ex);                        // full detail stays in the logs
        return ProblemDetail.forStatusAndDetail(HttpStatus.INTERNAL_SERVER_ERROR, "Unexpected error");
    }
}
```

The response for a missing order:

```json
{ "type": "https://api.acme.com/problems/order-not-found", "title": "Not Found",
  "status": 404, "detail": "Order 42 not found", "instance": "/api/orders/42" }
```

## Pitfalls & production gotchas

- **Catch-all hides 4xx.** A broad `Exception` handler can turn Spring's own 400s and 405s into 500s. Extending `ResponseEntityExceptionHandler` handles those first.
- **Exceptions in filters** (for example in Spring Security) never reach `@ControllerAdvice`; they are handled by the filter chain or Boot's `/error` endpoint.
- **Logging the same exception at every layer** floods the logs. Log once, at the boundary.
- **Using exceptions for normal flow** (like "not found" in a search) is slow and noisy; return an empty result instead.

## Interview angle

> **How do you handle exceptions globally in Spring Boot?** `@RestControllerAdvice` with `@ExceptionHandler` methods, ideally returning `ProblemDetail`.
>
> **What is RFC 9457?** The standard JSON format for HTTP API errors; Spring 6 supports it natively.
>
> **`@ResponseStatus` on an exception class vs a handler?** `@ResponseStatus` is quick but fixed; a handler can build a full body and pick the status dynamically.

## My notes

<p class="empty">Nothing here yet.</p>
