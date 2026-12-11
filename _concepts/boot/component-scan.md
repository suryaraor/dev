---
layout: concept
track: boot
n: 3
slug: component-scan
title: "Component Scanning & Stereotypes"
gist: "Spring finds your beans by scanning packages for annotated classes; @Bean methods register the ones you can't annotate."
layers: [container]
permalink: /boot/component-scan/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Spring needs a list of which classes should become beans. Writing that list by hand would be tedious, so Spring **scans** your packages at startup and picks up every class marked with an annotation like `@Component` or `@Service`.

For classes you can't annotate, such as a class from a library, you write a small `@Bean` method in a `@Configuration` class that builds the object yourself. Between the two, Spring ends up with the full set of beans.

**Words you'll meet below**

- **Stereotype annotation**: `@Component` and its specialisations `@Service`, `@Repository`, `@Controller`, `@RestController`.
- **`@Configuration`**: a class whose `@Bean` methods produce beans.
- **`@SpringBootApplication`**: the main-class annotation; it switches on configuration, auto-configuration and component scanning.
- **Base package**: the package where scanning starts; by default the main class's package.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Frameworks need some way to discover your code: Jakarta EE uses CDI bean discovery, Micronaut and Quarkus do it at build time, and Spring traditionally scans the classpath at startup. Annotations replaced the large XML files Spring used in the 2000s, and Java `@Configuration` classes replaced the rest.

**In this track.** Scanning is how classes become the beans that [dependency injection]({{ site.baseurl }}/boot/ioc-di/) wires. [Auto-configuration]({{ site.baseurl }}/boot/auto-configuration/) uses the same `@Configuration` and `@Bean` machinery, just loaded from libraries instead of found by scanning. Test slices like `@WebMvcTest` work by narrowing what gets scanned (see [test slices]({{ site.baseurl }}/boot/testing-slices/)).

**Where it shows up.** The package layout of every Spring Boot project, the "my bean isn't found" bug, and startup time: scanning a huge classpath is one reason Spring now offers ahead-of-time processing (see [packaging & startup]({{ site.baseurl }}/boot/packaging-startup/)).

</details>

## The idea

`@SpringBootApplication` = `@SpringBootConfiguration` + `@EnableAutoConfiguration` + `@ComponentScan`. Scanning starts at the main class's package and includes every sub-package.

The stereotypes are all `@Component` underneath, but they carry meaning:

- `@Service`: business logic. No extra behaviour, just intent.
- `@Repository`: data access. Adds translation of vendor exceptions into Spring's `DataAccessException` hierarchy.
- `@Controller` / `@RestController`: web endpoints; `@RestController` adds `@ResponseBody` to every method.

`@Configuration` classes are proxied (full mode) so that calling one `@Bean` method from another returns the same singleton rather than a new object. `@Configuration(proxyBeanMethods = false)` skips that proxy for faster startup when you don't need it.

## In code

```java
package com.acme.shop;          // scanning starts here

@SpringBootApplication
public class ShopApplication {
    public static void main(String[] args) { SpringApplication.run(ShopApplication.class, args); }
}

@Configuration(proxyBeanMethods = false)
class ClockConfig {
    @Bean
    Clock clock() { return Clock.systemUTC(); }      // a JDK class you can't annotate

    @Bean
    ObjectMapper auditMapper() {                       // a second, specially configured instance
        return JsonMapper.builder().findAndAddModules().build();
    }
}
```

## Pitfalls & production gotchas

- **Main class in the wrong package.** If `ShopApplication` sits in `com.acme.shop.app`, classes in `com.acme.shop.orders` are never scanned. Keep the main class at the root package.
- **Two beans of the same type by accident.** Adding your own `ObjectMapper` bean can switch off Boot's default one (auto-configuration backs off), changing JSON output everywhere. Name extra instances and mark the default `@Primary` if needed.
- **`@Bean` methods in a `@Component` class** are "lite" mode: calling one from another creates a new object each time.
- **Scanning library packages** with a broad `@ComponentScan("com")` slows startup and can pull in surprise beans.

## Interview angle

> **What's the difference between `@Component`, `@Service` and `@Repository`?** All are components found by scanning. `@Repository` adds exception translation; `@Service` only signals intent.
>
> **`@Bean` vs `@Component`?** `@Component` goes on your own class and is found by scanning. `@Bean` is a factory method, used for third-party classes or when construction needs logic.
>
> **Why are `@Configuration` classes proxied?** So inter-bean method calls return the container's singleton instead of creating a new object.

## My notes

<p class="empty">Nothing here yet.</p>
