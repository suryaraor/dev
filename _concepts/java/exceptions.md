---
layout: concept
track: java
n: 16
slug: exceptions
title: "Exceptions & try-with-resources"
gist: "Checked vs unchecked exceptions, how to design and translate them, and closing resources reliably."
layers: [service]
permalink: /java/exceptions/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When something goes wrong (a file is missing, a payment is declined, a value is invalid) Java code **throws an exception**, and the nearest suitable `catch` further up the call stack handles it. If nothing catches it, the thread dies and, in a web app, the request fails.

Java has two kinds: **checked** exceptions, which the compiler forces you to catch or declare (like `IOException`), and **unchecked** ones (subclasses of `RuntimeException`), which it doesn't. Modern Java code and frameworks like Spring lean heavily on unchecked exceptions. Alongside, **try-with-resources** makes sure files, connections and streams get closed even when something fails.

**Words you'll meet below**

- **Checked exception**: must be caught or declared with `throws`.
- **Unchecked exception**: a `RuntimeException` or `Error`; no compiler enforcement.
- **Stack trace**: the chain of method calls that led to the exception.
- **Cause**: the original exception wrapped inside another (`new X("msg", cause)`).
- **try-with-resources**: `try (var r = open()) { ... }`, which closes `r` automatically.
- **Suppressed exception**: an exception from `close()` attached to the main one rather than replacing it.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Checked exceptions are almost unique to Java; C#, Kotlin, Scala and most newer languages chose not to have them, and modern Java libraries mostly agree. Functional languages often model failure as values instead (Rust's `Result`), which Java can do with [sealed types]({{ site.baseurl }}/java/sealed-types/).

**In this track.** Exceptions don't mix well with [lambdas]({{ site.baseurl }}/java/lambdas/) and [streams]({{ site.baseurl }}/java/streams/), whose functional interfaces can't throw checked exceptions. Resource closing works with anything `AutoCloseable`, including `Files.lines` [streams]({{ site.baseurl }}/java/streams/).

**Where it shows up.** Spring's rule that only unchecked exceptions roll back a [transaction]({{ site.baseurl }}/boot/transactional/), Spring's translation of SQL exceptions into `DataAccessException`, and turning domain exceptions into HTTP responses with [`@ControllerAdvice`]({{ site.baseurl }}/boot/exception-handling/).

</details>

## The idea

- **Throw unchecked domain exceptions** (`OrderNotFoundException extends RuntimeException`) for business failures and programming errors.
- **Use checked exceptions** sparingly, for recoverable conditions the immediate caller must handle.
- **Translate at boundaries:** wrap low-level exceptions in meaningful ones, always passing the cause.
- **Handle once:** either handle (recover, retry, convert to a response) or let it propagate. Don't catch, log and rethrow at every layer.
- **try-with-resources** closes resources in reverse order and keeps the original exception, with close failures added as suppressed.
- Multi-catch: `catch (IOException | TimeoutException e)`.

## In code

```java
public class PaymentDeclinedException extends RuntimeException {
    private final String reason;
    public PaymentDeclinedException(String reason, Throwable cause) {
        super("Payment declined: " + reason, cause);
        this.reason = reason;
    }
    public String reason() { return reason; }
}

public Receipt charge(Order order) {
    try {
        return gateway.charge(order.total(), order.cardToken());
    } catch (GatewayTimeoutException e) {
        throw new PaymentUnavailableException(order.id(), e);        // translate, keep the cause
    }
}

public List<PriceRow> load(Path file) {
    try (var reader = Files.newBufferedReader(file);
         var lines = reader.lines()) {
        return lines.skip(1).map(PriceRow::parse).toList();
    } catch (IOException e) {
        throw new UncheckedIOException("cannot read " + file, e);
    }
}
```

## Pitfalls & production gotchas

- **Swallowing exceptions** (`catch (Exception e) {}`) hides failures; at minimum log with the stack trace.
- **Losing the cause.** `throw new MyException(e.getMessage())` drops the original stack trace; pass `e` as the cause.
- **Logging and rethrowing** at every layer prints the same stack trace five times.
- **Catching `Throwable` or `Error`** catches `OutOfMemoryError` and friends, which you can't meaningfully handle.
- **Exceptions for control flow** are slow (stack trace capture) and confusing.
- **Checked exceptions and Spring transactions:** they commit by default (see [`@Transactional`]({{ site.baseurl }}/boot/transactional/)).

## Interview angle

> **Checked vs unchecked?** Checked must be declared or caught and represent recoverable conditions; unchecked don't and usually represent programming errors or unrecoverable failures.
>
> **What does try-with-resources do?** Closes every `AutoCloseable` declared in it, in reverse order, even on exceptions, and records close failures as suppressed.
>
> **`final`, `finally`, `finalize`?** A modifier; a block that always runs after try/catch; a deprecated cleanup hook removed in practice (use `Cleaner` or try-with-resources).

## My notes

<p class="empty">Nothing here yet.</p>
