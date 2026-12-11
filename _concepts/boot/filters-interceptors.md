---
layout: concept
track: boot
n: 13
slug: filters-interceptors
title: "Filters vs Interceptors"
gist: "Filters wrap every request at the servlet level; interceptors wrap Spring MVC handlers and know which method will run."
layers: [filter, controller]
permalink: /boot/filters-interceptors/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some code needs to run for every request no matter which endpoint it hits: reading a correlation id, logging, checking an API key, setting the tenant. You could put it in every controller, but you'd forget somewhere.

Spring gives you two places for it. A **filter** sits in front of the whole Spring MVC machinery and sees every request, even ones for static files or ones that turn out to be 404s. An **interceptor** runs inside Spring MVC, around your controller method, so it knows exactly which handler was chosen.

**Words you'll meet below**

- **Servlet filter**: a `jakarta.servlet.Filter` that can inspect or change any request and response.
- **Filter chain**: the ordered list of filters a request passes through.
- **`OncePerRequestFilter`**: Spring's base class that guarantees a filter runs once per request.
- **`HandlerInterceptor`**: a Spring MVC hook with `preHandle`, `postHandle` and `afterCompletion`.
- **MDC**: the logging "mapped diagnostic context", per-thread values added to every log line.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** This is the middleware or chain-of-responsibility pattern found in every web stack: Express middleware, ASP.NET middleware, Django middleware. Spring Security itself is a large chain of filters. API gateways do the same thing one level up, across services.

**In this track.** Filters are step 2 of the [request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/); interceptors run between handler mapping and your [controller]({{ site.baseurl }}/boot/rest-controllers/). Filter exceptions bypass [`@ControllerAdvice`]({{ site.baseurl }}/boot/exception-handling/). The correlation id set here is what ties together logs and traces (see [Actuator]({{ site.baseurl }}/boot/actuator/)).

**Where it shows up.** Correlation ids, request logging, rate limiting, multi-tenancy, authentication (Spring Security) and CORS.

</details>

## The idea

| | Filter | Interceptor |
|---|---|---|
| Level | Servlet container | Spring MVC |
| Sees | Every request, including static files and 404s | Requests mapped to a handler |
| Knows the handler | No | Yes (`HandlerMethod`) |
| Can replace request or response objects | Yes (wrappers) | No |
| Typical use | Security, CORS, correlation ids, compression | Per-endpoint checks, auditing, timing |

## In code

```java
@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
class CorrelationIdFilter extends OncePerRequestFilter {
    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        String id = Optional.ofNullable(req.getHeader("X-Correlation-Id"))
                            .orElse(UUID.randomUUID().toString());
        MDC.put("correlationId", id);
        res.setHeader("X-Correlation-Id", id);
        try { chain.doFilter(req, res); }
        finally { MDC.remove("correlationId"); }          // threads are reused: always clean up
    }
}

class AuditInterceptor implements HandlerInterceptor {
    @Override
    public boolean preHandle(HttpServletRequest req, HttpServletResponse res, Object handler) {
        if (handler instanceof HandlerMethod hm && hm.hasMethodAnnotation(Audited.class)) {
            audit.record(req.getRequestURI());
        }
        return true;                                       // false stops the request here
    }
}

@Configuration
class WebConfig implements WebMvcConfigurer {
    @Override
    public void addInterceptors(InterceptorRegistry r) {
        r.addInterceptor(new AuditInterceptor()).addPathPatterns("/api/**");
    }
}
```

## Pitfalls & production gotchas

- **Not cleaning up `ThreadLocal`s and MDC** leaks one request's data into the next request on the same thread.
- **Reading the body in a filter** consumes the stream; wrap it in `ContentCachingRequestWrapper` if you need it twice.
- **Order relative to Spring Security.** A filter that needs the authenticated user must run after the security filter chain.
- **`@Component` filters are registered for all URLs** automatically; use a `FilterRegistrationBean` to restrict them.

## Interview angle

> **When would you use a filter instead of an interceptor?** When it must see every request or wrap the request/response (security, CORS, correlation ids). Interceptors when you need the handler or only care about MVC endpoints.
>
> **Is Spring Security a filter or an interceptor?** A filter chain (`DelegatingFilterProxy` to `FilterChainProxy`), plus method security via AOP.
>
> **How do you propagate a correlation id?** Read or create it in a filter, put it in the MDC and response header, and pass it on outgoing calls (tracing does this automatically).

## My notes

<p class="empty">Nothing here yet.</p>
