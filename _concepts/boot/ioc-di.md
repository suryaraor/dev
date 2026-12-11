---
layout: concept
track: boot
n: 1
slug: ioc-di
title: "Inversion of Control & Dependency Injection"
gist: "Objects don't build their own collaborators; the container builds everything and hands each object what it needs."
layers: [container]
permalink: /boot/ioc-di/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In plain Java, a class that needs a database helper creates one itself with `new`. That ties the two classes together for good: you can't swap the helper for a fake in a test, or for a different implementation in production, without editing the class.

**Inversion of Control** flips this. Your class just *declares* what it needs, usually as constructor parameters, and something else (the **Spring container**) creates the objects and passes them in. Passing them in is called **dependency injection**. Your code stops being in charge of wiring and simply does its job.

**Words you'll meet below**

- **Bean**: an object created and managed by the Spring container.
- **ApplicationContext**: the container itself. It holds every bean and knows how they connect.
- **Dependency**: another object a class needs to do its work.
- **Constructor injection**: receiving dependencies as constructor parameters, the recommended style.
- **Qualifier**: a label that picks one bean when several have the same type.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Dependency injection is how large object-oriented codebases stay changeable. It is the "D" in SOLID (depend on abstractions) made practical, and it predates Spring: Martin Fowler named the pattern in 2004, and Guice, CDI (Jakarta EE), Dagger and Angular all use it. Spring made it mainstream in Java and built everything else on top of it.

**In this track.** Everything that follows assumes it. [Bean scopes & lifecycle]({{ site.baseurl }}/boot/bean-lifecycle/) explains when beans are created and destroyed, [component scanning]({{ site.baseurl }}/boot/component-scan/) explains how Spring finds them, and [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/) is simply Spring Boot registering beans for you. The [AOP proxies]({{ site.baseurl }}/boot/aop-proxies/) behind `@Transactional` only work because the container hands out the objects.

**Where it shows up.** Every Spring Boot service you'll touch at work. It is also why unit tests can pass in a mock instead of a real repository (see [test slices]({{ site.baseurl }}/boot/testing-slices/)), and why the container can refuse to start when two beans depend on each other in a circle: that is a cycle in a dependency [graph](https://suryarao.in/msds/ds/graphs/).

</details>

## The idea

The container reads bean definitions (from annotated classes and `@Bean` methods), works out the dependency graph, creates the beans in the right order and injects each one into the beans that need it. By default every bean is a **singleton**: one shared instance per container.

There are three ways to inject:

- **Constructor injection:** dependencies are `final` fields set in the constructor. The object is never half-built, and tests can call the constructor directly. Use this.
- **Setter injection:** for genuinely optional dependencies.
- **Field injection** (`@Autowired` on a field): short, but hides dependencies, blocks `final`, and needs reflection to test. Avoid it in new code.

With a single constructor, `@Autowired` is not needed at all.

## In code

```java
public interface PaymentGateway { Receipt charge(Order order); }

@Component
class StripeGateway implements PaymentGateway { /* ... */ }

@Service
public class CheckoutService {
    private final PaymentGateway gateway;
    private final OrderRepository orders;

    // one constructor: Spring injects both, no @Autowired needed
    public CheckoutService(PaymentGateway gateway, OrderRepository orders) {
        this.gateway = gateway;
        this.orders = orders;
    }

    public Receipt checkout(long orderId) {
        Order order = orders.findById(orderId).orElseThrow();
        return gateway.charge(order);
    }
}
```

In a unit test there is no container at all: `new CheckoutService(fakeGateway, fakeRepo)`.

When two beans implement the same interface, pick one with `@Primary` on the default, or `@Qualifier("stripe")` at the injection point. Injecting `List<PaymentGateway>` gives you all of them.

## Pitfalls & production gotchas

- **Circular dependencies.** A needs B and B needs A. Spring Boot 2.6+ refuses to start by default, which is good: it is usually a sign that a third class is hiding inside the two. Extract it rather than setting `spring.main.allow-circular-references=true`.
- **"No qualifying bean" / "expected single matching bean but found 2".** The first means the class isn't a bean (not scanned, or its auto-configuration condition failed). The second needs `@Primary` or `@Qualifier`.
- **Calling `new` on a bean class.** You get a plain object with nothing injected and no proxy, so `@Transactional` and `@Cacheable` silently do nothing.
- **Singletons holding request data.** A singleton bean is shared by every thread. A mutable field on it is a race condition waiting to happen.

## Interview angle

> **What's the difference between IoC and DI?** IoC is the general principle (the framework calls your code and controls object creation). DI is the specific technique of passing dependencies in rather than looking them up.
>
> **Why prefer constructor injection?** Immutability (`final` fields), the object can't exist without its dependencies, dependencies are visible in one place, and tests don't need Spring.
>
> **What's the difference between `BeanFactory` and `ApplicationContext`?** `ApplicationContext` extends `BeanFactory` and adds events, internationalization, environment and profiles, and eager creation of singletons. In practice you always use an `ApplicationContext`.

## My notes

<p class="empty">Nothing here yet.</p>
