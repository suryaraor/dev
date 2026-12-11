---
layout: concept
track: boot
n: 9
slug: dispatcher-servlet
title: "DispatcherServlet & the Request Lifecycle"
gist: "One front controller receives every HTTP request, finds the right handler, converts the body and writes the response."
layers: [filter, controller]
permalink: /boot/dispatcher-servlet/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When a browser sends `GET /orders/42`, something has to decide which of your methods should handle it, turn the path and query parameters into Java arguments, call the method, and turn the returned object into JSON.

In Spring MVC that something is the **DispatcherServlet**: one central "front controller" that every request passes through. It asks a series of helper objects to find the handler, convert the arguments, run interceptors and render the result. Knowing the order these steps run in explains most web-layer surprises.

**Words you'll meet below**

- **Servlet**: the Jakarta EE interface for handling HTTP requests; Tomcat calls servlets.
- **Front controller**: one entry point that routes all requests.
- **Handler mapping**: finds which controller method matches a request.
- **Handler adapter**: actually calls that method, resolving its arguments.
- **HttpMessageConverter**: turns request bodies into objects and objects into response bodies (JSON via Jackson).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The front-controller pattern is in almost every web framework: Rails' router, Express's app, Django's URL dispatcher. Spring offers two stacks on top of it: Spring MVC (servlet-based, one thread per request, now with virtual threads) and Spring WebFlux (reactive, non-blocking). Most enterprise apps use MVC.

**In this track.** Requests reach the DispatcherServlet only after the [servlet filters]({{ site.baseurl }}/boot/filters-interceptors/), including Spring Security. It then calls your [REST controllers]({{ site.baseurl }}/boot/rest-controllers/), runs [validation]({{ site.baseurl }}/boot/validation/) on arguments, and routes exceptions to [`@ControllerAdvice`]({{ site.baseurl }}/boot/exception-handling/).

**Where it shows up.** 404s for endpoints that "definitely exist", 415 Unsupported Media Type, wrong JSON date formats, and request-scoped data: all are explained by this pipeline.

</details>

## The idea

The path of one request:

1. **Tomcat** accepts the connection and takes a thread (a virtual thread if `spring.threads.virtual.enabled=true`).
2. **Filter chain**: encoding, CORS, Spring Security, your own filters.
3. **DispatcherServlet** asks each `HandlerMapping` for a handler: `RequestMappingHandlerMapping` matches `@GetMapping` etc.
4. **Interceptors** `preHandle` run.
5. **HandlerAdapter** resolves arguments (`@PathVariable`, `@RequestParam`, `@RequestBody` via an `HttpMessageConverter`), runs validation, calls your method.
6. The return value is written by a converter (JSON for `@RestController`), chosen by **content negotiation** on the `Accept` header.
7. Interceptors `postHandle` / `afterCompletion`; exceptions go to `HandlerExceptionResolver`s, including `@ControllerAdvice`.
8. Filters unwind; the response is sent.

## In code

```java
@RestController
@RequestMapping("/orders")
class OrderController {
    @GetMapping("/{id}")
    OrderDto get(@PathVariable long id,
                 @RequestHeader(value = "X-Tenant", required = false) String tenant) {
        return service.find(id, tenant);        // Jackson converter writes JSON
    }
}
```

Useful settings:

```yaml
spring:
  threads:
    virtual:
      enabled: true          # Java 21: one cheap virtual thread per request
  mvc:
    problemdetails:
      enabled: true          # RFC 9457 error bodies
server:
  tomcat:
    threads:
      max: 200               # platform-thread pool, when not using virtual threads
```

## Pitfalls & production gotchas

- **Thread-pool exhaustion.** With platform threads, 200 requests waiting on a slow downstream call block everyone else. Timeouts on every outbound call, or virtual threads, fix most of it.
- **Open Session In View** is on by default (`spring.jpa.open-in-view`), keeping a database connection for the whole request including JSON rendering. Boot logs a warning; turn it off and fetch what you need in the service (see [lazy loading]({{ site.baseurl }}/jpa/fetch-types/)).
- **Trailing slashes.** Spring 6 no longer matches `/orders/` to `/orders`.
- **415 and 406.** A missing or wrong `Content-Type` gives 415; an `Accept` header the converters can't satisfy gives 406.

## Interview angle

> **Walk me through what happens when a request hits a Spring Boot app.** Tomcat thread, filters, DispatcherServlet, handler mapping, interceptors, argument resolution and validation, controller, message converter, exception resolvers.
>
> **Filter vs interceptor?** Filters are servlet-level and see every request, including static ones; interceptors are Spring MVC and know which handler will run.
>
> **MVC or WebFlux?** MVC for typical blocking code (JDBC, JPA), especially now with virtual threads; WebFlux when the whole stack is non-blocking and you need streaming or very high concurrency.

## My notes

<p class="empty">Nothing here yet.</p>
