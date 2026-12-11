---
layout: concept
track: jvm
n: 2
slug: class-loading
title: "Class Loading"
gist: "Classes are loaded lazily by a hierarchy of class loaders, linked, verified and initialised on first use."
layers: [container]
permalink: /jvm/class-loading/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The JVM doesn't load every class in your application at startup. It loads each class the first time something needs it: when you create an instance, call a static method, or touch a static field. That lazy loading is part of why a big Spring app takes seconds to start (thousands of classes) and why the first call to some code path is slower.

Loading is done by **class loaders**, arranged in a hierarchy. Each one asks its parent first, so JDK classes always come from the JDK. Frameworks and app servers add their own loaders, which is where "same class name, different class" errors come from.

**Words you'll meet below**

- **Class loader**: an object that finds class bytes and turns them into a `Class`.
- **Bootstrap / platform / application loader**: the built-in hierarchy, for core JDK, other JDK modules, and your classpath.
- **Parent delegation**: asking the parent loader before loading a class yourself.
- **Linking**: verification, preparation of static fields and resolution of references.
- **Static initialiser**: `static { ... }` code run once when a class is initialised.
- **Metaspace**: native memory where class metadata lives.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Dynamic loading is what makes the JVM extensible at runtime: plugins, hot reload in development tools, app servers running many applications, OSGi bundles. The same flexibility causes classpath conflicts ("jar hell") that build tools and module systems try to tame.

**In this track.** Loaded classes occupy [metaspace]({{ site.baseurl }}/jvm/memory-areas/); leaking class loaders is a classic [memory leak]({{ site.baseurl }}/jvm/memory-leaks/). Loading and initialising thousands of classes dominates [startup time]({{ site.baseurl }}/jvm/startup/), which class data sharing speeds up. [Modules]({{ site.baseurl }}/java/modules/) add boundaries on top of loaders.

**Where it shows up.** `ClassNotFoundException` and `NoClassDefFoundError`, `NoSuchMethodError` from mixed library versions, Spring Boot's nested-jar launcher, DevTools restarts, and static initialisers that fail once and leave a class unusable.

</details>

## The idea

Phases: **loading** (find bytes), **linking** (verify, prepare statics with defaults, resolve symbols lazily), **initialisation** (run static initialisers, in textual order, exactly once, thread-safely).

A class is initialised on first: `new`, static method call, non-constant static field access, reflection like `Class.forName`, or initialisation of a subclass.

Errors decoded:

- **`ClassNotFoundException`**: an explicit lookup by name (`Class.forName`) failed. The jar is missing.
- **`NoClassDefFoundError`**: the class was present at compile time but can't be loaded now, *or its static initialiser previously failed* (look for the earlier `ExceptionInInitializerError`).
- **`NoSuchMethodError` / `NoSuchFieldError`**: compiled against one version of a library, running with another.
- **`ClassCastException: X cannot be cast to X`**: the same class loaded by two different loaders.

## In code

```java
// the initialisation-on-demand holder idiom: lazy, thread-safe, no locks
public final class Registry {
    private Registry() { }
    private static class Holder { static final Registry INSTANCE = new Registry(); }
    public static Registry get() { return Holder.INSTANCE; }   // Holder initialised on first call
}
```

```bash
java -Xlog:class+load:file=classload.log -jar app.jar     # what is loaded, from where
jcmd <pid> VM.classloader_stats                            # loaders and their sizes
mvn dependency:tree -Dverbose | grep conflict              # find version clashes behind NoSuchMethodError
```

## Pitfalls & production gotchas

- **Failing static initialisers** turn every later use into `NoClassDefFoundError`; the real cause is in the first error.
- **Dependency version conflicts.** Two libraries pulling different versions of the same jar; Maven picks the nearest, Gradle the highest. Use the Spring Boot BOM and check the dependency tree.
- **Heavy static initialisation** (loading files, opening connections) slows startup and is hard to test; prefer beans with lifecycle methods.
- **Class loader leaks** in app servers and hot-reload setups: a lingering reference to one class keeps the whole application's classes in memory.

## Interview angle

> **`ClassNotFoundException` vs `NoClassDefFoundError`?** The first is a checked exception from an explicit name lookup; the second is an error when a class referenced in compiled code can't be loaded or failed to initialise.
>
> **What is parent delegation?** A loader asks its parent first, so core classes can't be replaced by application jars.
>
> **When is a class initialised?** On first active use: instance creation, static method call, non-constant static field access, reflection or subclass initialisation.

## My notes

<p class="empty">Nothing here yet.</p>
