---
layout: concept
track: jvm
n: 1
slug: jvm-architecture
title: "JVM Architecture: JDK, JRE, Bytecode & HotSpot"
gist: "Java compiles to bytecode, and the JVM loads, verifies, interprets and JIT-compiles it while managing memory for you."
layers: [container]
permalink: /jvm/jvm-architecture/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When you run `javac`, your Java doesn't become machine code. It becomes **bytecode**: compact instructions for an imaginary computer, the **Java Virtual Machine**. The real JVM on each machine (Windows, Linux, a container) reads that bytecode and runs it, which is why the same jar works everywhere.

The JVM does much more than translate. It loads classes when they're first needed, checks the bytecode is safe, starts by interpreting it, watches which methods are hot, compiles those to optimised machine code, and cleans up memory you no longer use. Almost every performance question about Java is really a question about one of these jobs.

**Words you'll meet below**

- **Bytecode**: the platform-independent instruction set in `.class` files.
- **JVM**: the virtual machine that executes bytecode; HotSpot is the standard implementation.
- **JDK / JRE**: the development kit (compiler, tools, runtime) / the runtime alone.
- **Interpreter**: executes bytecode one instruction at a time.
- **JIT compiler**: compiles hot bytecode to native machine code at runtime.
- **Garbage collector**: frees memory used by objects no longer reachable.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Write once, run anywhere" (1995) made the JVM one of the most successful runtimes ever. Kotlin, Scala, Clojure and Groovy all compile to the same bytecode. .NET's CLR and JavaScript's V8 follow the same pattern: bytecode or source, an interpreter, and a JIT that optimises hot code. GraalVM adds ahead-of-time compilation to native executables.

**In this track.** This page is the map. The following pages zoom in on [class loading]({{ site.baseurl }}/jvm/class-loading/), [memory areas]({{ site.baseurl }}/jvm/memory-areas/), [garbage collection]({{ site.baseurl }}/jvm/gc-basics/) and the [JIT]({{ site.baseurl }}/jvm/jit/), then on diagnosing problems with [heap dumps]({{ site.baseurl }}/jvm/heap-dumps/), [thread dumps]({{ site.baseurl }}/jvm/thread-dumps/), [JFR]({{ site.baseurl }}/jvm/jfr/) and [profilers]({{ site.baseurl }}/jvm/profiling/).

**Where it shows up.** Choosing a base image (`eclipse-temurin:21-jre`), reading `java -version` output in an incident, and every startup, memory or CPU question about a running service. The [modern Java]({{ site.baseurl }}/java/java-releases/) features all compile to this same bytecode.

</details>

## The idea

The life of a class:

1. `javac` compiles `.java` to `.class` bytecode (stack-based instructions like `iload`, `invokevirtual`).
2. The **class loader** finds and loads the class when it's first used.
3. The **verifier** checks the bytecode is type-safe and won't corrupt memory.
4. The **interpreter** starts executing it immediately.
5. **Profiling counters** track hot methods and loops; the **JIT** (C1, then C2) compiles them to native code with optimisations based on observed behaviour.
6. Objects live on the **heap**, managed by the **garbage collector**.

Distributions: OpenJDK is the source; Eclipse Temurin, Amazon Corretto, Azul Zulu, Microsoft, Red Hat and Oracle all ship builds. They behave the same for application code; support terms differ.

## In code

```bash
javac Hello.java
javap -c Hello.class          # disassemble: see the bytecode javac produced

java -version                 # vendor, version, VM mode
java -XX:+PrintFlagsFinal -version | grep -E 'MaxHeapSize|UseG1GC|ActiveProcessorCount'
jcmd <pid> VM.version         # the same, for a running process
jcmd <pid> VM.flags           # flags actually in effect
```

```text
public static void main(java.lang.String[]);
  Code:
     0: getstatic     #7    // Field java/lang/System.out:Ljava/io/PrintStream;
     3: ldc           #13   // String Hello
     5: invokevirtual #15   // Method java/io/PrintStream.println:(Ljava/lang/String;)V
     8: return
```

## Pitfalls & production gotchas

- **JDK in production images.** You only need a JRE (or a `jlink` runtime); a full JDK adds size and attack surface. Keep `jcmd` available another way, or use a JDK image deliberately for diagnostics.
- **Mismatched versions.** Bytecode compiled for 21 won't run on 17 (`UnsupportedClassVersionError`).
- **Warm-up.** A freshly started JVM runs interpreted code; the first requests are slower. Load tests must warm up first.
- **Vendor differences** are minor but real for support timelines and some flags; standardise on one.

## Interview angle

> **JDK vs JRE vs JVM?** The JVM executes bytecode; the JRE is the JVM plus class libraries; the JDK adds the compiler and tools.
>
> **What happens between `java -jar app.jar` and your code running?** JVM startup, class loading and verification, interpretation, then JIT compilation of hot code.
>
> **Why is Java "slow to start but fast when warm"?** It starts interpreted and optimises based on runtime profiling, which takes time but produces code tuned to real behaviour.

## My notes

<p class="empty">Nothing here yet.</p>
