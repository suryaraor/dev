---
layout: concept
track: java
n: 19
slug: annotations-reflection
title: "Annotations & Reflection"
gist: "Metadata on code, read at compile time or runtime; the mechanism behind Spring, JPA, Jackson and JUnit."
layers: [container]
permalink: /java/annotations-reflection/
---

<div class="intro" markdown="1">

**New to this? Start here.**

`@Service`, `@Entity`, `@Test`, `@JsonProperty`: modern Java code is full of **annotations**. On their own they do nothing; they're labels attached to classes, methods and fields. Something else has to read them and act.

That something is usually **reflection**: the ability of a running program to inspect classes, find their annotations, read fields and call methods by name. Spring uses it to find beans and inject dependencies, JPA to map entities, Jackson to serialise objects, JUnit to find tests. Understanding it explains a lot of "framework magic", and its costs.

**Words you'll meet below**

- **Annotation**: metadata attached to code, declared with `@interface`.
- **Retention**: whether an annotation is kept in source only, in the class file, or at runtime.
- **Target**: which elements an annotation may be placed on (type, method, field...).
- **Reflection**: inspecting and using classes, methods and fields at runtime (`Class`, `Method`, `Field`).
- **Annotation processor**: a compiler plugin that reads annotations at build time and generates code (Lombok, MapStruct).
- **Meta-annotation**: an annotation on an annotation, such as `@Service` being annotated with `@Component`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Annotations (Java 5) replaced the XML configuration of early enterprise Java. The industry trend now moves some of this work from runtime reflection to **build time**: annotation processors, Spring AOT, Micronaut and Quarkus generate code ahead of time for faster startup and GraalVM native images, where reflection must be declared up front.

**In this track.** [Records]({{ site.baseurl }}/java/records/) and [enums]({{ site.baseurl }}/java/enums/) are reflectable like any class. Reflection and strong encapsulation collide in the [module system]({{ site.baseurl }}/java/modules/). Annotations with `@Retention(RUNTIME)` drive most framework features.

**Where it shows up.** [Component scanning]({{ site.baseurl }}/boot/component-scan/), meta-annotations like `@RestController`, [custom validation constraints]({{ site.baseurl }}/boot/validation/), [AOP pointcuts on annotations]({{ site.baseurl }}/boot/aop-proxies/) and [native images]({{ site.baseurl }}/boot/packaging-startup/), which need reflection hints.

</details>

## The idea

- Declare an annotation with `@interface`, choose `@Retention` (`SOURCE`, `CLASS`, `RUNTIME`) and `@Target`.
- **Meta-annotations / composed annotations**: Spring treats `@Service` as `@Component` because `@Service` is annotated with it. You can build your own (`@TransactionalService`).
- Reflection API: `clazz.getDeclaredMethods()`, `method.isAnnotationPresent(X.class)`, `field.setAccessible(true)`, `method.invoke(obj)`.
- **Costs:** reflective calls are slower than direct ones (much improved by method handles since Java 18), bypass compile-time checks, and break with renames.
- **Strong encapsulation** (Java 17) blocks reflective access to JDK internals unless opened.

## In code

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface Timed {
    String value() default "";
}

// a composed annotation, Spring style
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
@Service
@Transactional(readOnly = true)
public @interface ReadService { }

// a tiny reflective scanner
for (Method m : ReportService.class.getDeclaredMethods()) {
    Timed t = m.getAnnotation(Timed.class);
    if (t != null) {
        String name = t.value().isEmpty() ? m.getName() : t.value();
        System.out.println("timed method: " + name);
    }
}

// calling a method by name
Method m = Order.class.getMethod("total");
BigDecimal total = (BigDecimal) m.invoke(order);
```

## Pitfalls & production gotchas

- **Wrong retention.** An annotation without `@Retention(RUNTIME)` is invisible to reflection, so the framework silently ignores it.
- **Reflection in hot paths** without caching `Method` objects is slow; frameworks cache aggressively.
- **Native images and reflection.** GraalVM removes what it can't see; libraries need reflection configuration or hints.
- **Annotation soup.** A class with ten annotations is configuration in disguise; consider whether plain code would be clearer.
- **`setAccessible(true)`** on JDK internals fails on Java 17+ without `--add-opens`.

## Interview angle

> **How does Spring know a class is a bean?** Component scanning reads class files for `@Component` (or meta-annotated equivalents) and registers bean definitions.
>
> **What does `@Retention` control?** Whether an annotation is discarded by the compiler, kept in class files, or available at runtime via reflection.
>
> **Why are frameworks moving away from runtime reflection?** Startup time, memory and native-image support; build-time code generation avoids all three costs.

## My notes

<p class="empty">Nothing here yet.</p>
