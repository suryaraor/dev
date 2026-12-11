---
layout: concept
track: java
n: 11
slug: interfaces
title: "Interfaces: Default, Static & Private Methods"
gist: "Interfaces can carry behaviour now, which lets APIs evolve without breaking implementers; prefer composition over deep inheritance."
layers: [service]
permalink: /java/interfaces/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An **interface** describes what something can do (`PaymentGateway` can `charge`) without saying how. Classes implement it, and code that depends on the interface works with any implementation: the basis of dependency injection and testing with fakes.

Since Java 8, interfaces can also contain **default methods** (with a body that implementers inherit), **static methods** (helpers that belong to the interface) and, since Java 9, **private methods** to share code between them. This is how `List` gained `sort` and `Map` gained `getOrDefault` without breaking every existing implementation.

**Words you'll meet below**

- **Abstract method**: a method with no body that implementing classes must provide.
- **Default method**: an interface method with a body, inherited unless overridden.
- **Functional interface**: an interface with exactly one abstract method, usable with lambdas.
- **Diamond problem**: a class inheriting the same default method from two interfaces.
- **Composition over inheritance**: building behaviour by holding collaborators rather than extending classes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Programming to interfaces is the backbone of SOLID design, especially dependency inversion. Default methods are Java's version of traits or mixins (Scala traits, Rust traits with default implementations), added mainly so the collections API could evolve for [lambdas]({{ site.baseurl }}/java/lambdas/) and [streams]({{ site.baseurl }}/java/streams/).

**In this track.** Functional interfaces are what [lambdas]({{ site.baseurl }}/java/lambdas/) implement. [Sealed interfaces]({{ site.baseurl }}/java/sealed-types/) restrict who may implement them; [enums]({{ site.baseurl }}/java/enums/) and [records]({{ site.baseurl }}/java/records/) can implement interfaces too.

**Where it shows up.** Spring's injection by interface (see [dependency injection]({{ site.baseurl }}/boot/ioc-di/)), Spring Data repository interfaces, JDK proxies, `WebMvcConfigurer` with its empty default methods, and every port-and-adapter architecture.

</details>

## The idea

- **Default methods** add behaviour to an interface without breaking implementers. Use them for convenience methods built on the abstract ones, not to hold state (interfaces have no instance fields).
- **Static methods** are factories and helpers (`Comparator.comparing`, `List.of`).
- **Private methods** share code between default methods.
- **Conflicts:** a class method beats any default; a more specific interface beats a less specific one; otherwise the class must override and choose with `A.super.method()`.
- Abstract classes still make sense when you need shared state or constructors.

## In code

```java
public interface Discount {
    BigDecimal apply(BigDecimal price);                       // the one abstract method

    default Discount then(Discount next) {                    // composition via a default method
        return price -> next.apply(apply(price));
    }

    static Discount percent(int pct) {
        return price -> price.multiply(BigDecimal.valueOf(100 - pct)).movePointLeft(2);
    }

    static Discount none() { return price -> price; }
}

Discount blackFriday = Discount.percent(20).then(Discount.percent(5));
BigDecimal paid = blackFriday.apply(new BigDecimal("100.00"));   // 76.0000

interface Audited {
    default String describe() { return "audited " + id(); }
    long id();
}
interface Archived {
    default String describe() { return "archived"; }
}
record Doc(long id) implements Audited, Archived {
    public String describe() { return Audited.super.describe(); }   // resolve the conflict
}
```

## Pitfalls & production gotchas

- **Default methods as a dumping ground.** Lots of behaviour in an interface makes it a hidden abstract class; keep defaults thin.
- **Adding a default method can still break callers** if an implementing class already has a method with the same signature but different meaning.
- **Deep inheritance hierarchies** (five levels of abstract classes) are fragile; prefer small interfaces and composition.
- **Interfaces with one implementation forever** add indirection; create them when you need a seam (testing, multiple implementations, module boundaries).

## Interview angle

> **Why were default methods added?** To evolve existing interfaces (like `Collection` gaining `stream()`) without breaking every implementation.
>
> **Abstract class vs interface today?** Interfaces for capabilities and multiple inheritance of behaviour; abstract classes when you need state, constructors or protected members.
>
> **How is a default method conflict resolved?** Class wins, then the most specific interface; otherwise override and call `X.super.m()`.

## My notes

<p class="empty">Nothing here yet.</p>
