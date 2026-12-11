---
layout: concept
track: java
n: 20
slug: modules
title: "The Module System (JPMS)"
gist: "Explicit module boundaries and dependencies, strong encapsulation of internals, and custom runtime images with jlink."
layers: [container]
permalink: /java/modules/
---

<div class="intro" markdown="1">

**New to this? Start here.**

For most of Java's life, every public class in every jar on the classpath was visible to everything else. Libraries' "internal" packages were used anyway, and a missing jar only showed up as a `NoClassDefFoundError` at runtime.

The **Java Platform Module System** (Java 9) adds an explicit layer: a module declares which packages it **exports** and which modules it **requires**, in a `module-info.java` file. The JDK itself was split into modules, which allows small custom runtimes. Most Spring Boot applications still run on the classpath, but modules explain the "illegal reflective access" and `--add-opens` errors you meet when upgrading.

**Words you'll meet below**

- **Module**: a named set of packages with a `module-info.java` descriptor.
- **`requires` / `exports`**: modules this one depends on / packages it makes public.
- **`opens`**: allow deep reflection into a package at runtime (needed by frameworks).
- **Classpath vs module path**: the old flat list of jars vs the new list of modules.
- **Automatic module**: a plain jar placed on the module path, given a module name automatically.
- **`jlink`**: a tool that builds a custom Java runtime containing only the modules you need.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Module systems exist in most ecosystems (Go modules, JavaScript ES modules, .NET assemblies, OSGi in older Java). JPMS mainly served the JDK itself, letting it encapsulate internals and shrink. In application code, many teams get module-like boundaries from build tools, ArchUnit tests or Spring Modulith instead.

**In this track.** Modules are why the [Java 8 to 11+ upgrade]({{ site.baseurl }}/java/java-releases/) breaks some libraries, and why [reflection]({{ site.baseurl }}/java/annotations-reflection/) into JDK internals needs `--add-opens`. `opens` is what lets frameworks read private fields.

**Where it shows up.** Upgrade errors, building slim container images with `jlink` (see [packaging]({{ site.baseurl }}/boot/packaging-startup/)), and library authors publishing a proper `module-info`.

</details>

## The idea

- `module-info.java` lives at the source root: `module com.acme.billing { requires java.sql; exports com.acme.billing.api; }`.
- **Strong encapsulation:** non-exported packages are inaccessible, even to reflection, unless `opens`ed.
- **Classpath apps** run in the "unnamed module": they can read everything on the classpath, but JDK internals are still closed (since Java 17).
- **Services:** `provides ... with ...` and `uses ...` replace `META-INF/services` with a typed version.
- **`jlink`** plus `jdeps` (to discover needed modules) produce runtimes of 40 to 80 MB instead of a full JDK.

## In code

```java
// module-info.java
module com.acme.billing {
    requires java.net.http;
    requires transitive com.acme.money;     // consumers of billing also read money
    exports com.acme.billing.api;           // public API
    opens com.acme.billing.model to com.fasterxml.jackson.databind;   // reflection for Jackson only
}
```

```bash
# which JDK modules does the app need?
jdeps --ignore-missing-deps --print-module-deps --class-path 'lib/*' app.jar
# build a slim runtime with just those
jlink --add-modules java.base,java.logging,java.naming,java.sql,jdk.unsupported \
      --strip-debug --no-header-files --no-man-pages --output /opt/jre
```

When a library reflects into the JDK on Java 17+:

```bash
java --add-opens java.base/java.lang=ALL-UNNAMED -jar app.jar   # a stopgap; upgrade the library instead
```

## Pitfalls & production gotchas

- **Split packages.** The same package in two modules is illegal on the module path; common with old libraries.
- **Frameworks and reflection.** Modular apps must `opens` packages to Spring, Hibernate and Jackson, or use `open module`.
- **`--add-opens` everywhere** silences the problem but keeps you on old library versions; track and remove them.
- **Low adoption in apps.** Don't modularise a Spring Boot app just because you can; the benefit is mostly for libraries and runtimes.
- **`jlink` images** must include every module used reflectively (like `jdk.crypto.ec` for TLS); test them.

## Interview angle

> **What problems does JPMS solve?** Reliable configuration (missing modules fail at startup), strong encapsulation, and a modular JDK for smaller runtimes.
>
> **`exports` vs `opens`?** `exports` allows compile-time and runtime access to public types; `opens` allows deep reflection, including private members, at runtime.
>
> **Why do some libraries fail on Java 17 with `InaccessibleObjectException`?** Strong encapsulation closed JDK internals they accessed reflectively.

## My notes

<p class="empty">Nothing here yet.</p>
