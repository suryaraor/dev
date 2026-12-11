---
layout: concept
track: test
n: 17
slug: architecture-tests
title: "Architecture Tests with ArchUnit"
gist: "Encode layering, dependency and naming rules as unit tests so the architecture can't erode silently."
layers: [service]
permalink: /test/architecture-tests/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Every codebase has architectural rules: controllers don't talk to repositories directly, the domain package doesn't depend on Spring or JPA, module A never imports module B's internals, no one uses `java.util.Date`. They live in a wiki page and in senior developers' heads, and they erode with every rushed pull request.

**ArchUnit** turns those rules into ordinary JUnit tests that analyse your compiled classes. When someone adds a forbidden dependency, the build fails with a clear message naming the offending class. The architecture becomes something the build enforces, not something reviewers have to remember.

**Words you'll meet below**

- **ArchUnit**: a Java library for checking architecture rules in unit tests.
- **Layered architecture rule**: which layers may access which.
- **Dependency rule**: which packages may depend on which.
- **Cycle check**: detecting circular dependencies between packages or modules.
- **Freezing**: recording existing violations so only new ones fail the build.
- **Spring Modulith verification**: module boundary checks built on ArchUnit.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Fitness functions (from *Building Evolutionary Architectures*) are automated checks that an architecture keeps its desired properties; ArchUnit is the Java tool for code-structure fitness functions. Spring Modulith uses it to verify [module boundaries]({{ site.baseurl }}/micro/modular-monolith/).

**In this track.** Architecture tests sit beside [unit tests]({{ site.baseurl }}/test/junit5/) in the [test strategy]({{ site.baseurl }}/test/test-strategy/), run in [CI]({{ site.baseurl }}/test/tests-in-ci/), and help when [testing legacy code]({{ site.baseurl }}/test/legacy-code/) (freeze existing violations).

**Where it shows up.** Hexagonal and layered codebases, modular monoliths, large teams, and migrations away from deprecated APIs.

</details>

## The idea

- **Start with a few high-value rules**: layering, domain independence from frameworks, no cycles, banned APIs.
- **Freeze existing violations** in legacy code so the rule applies to new code immediately while old violations are paid down.
- **Clear rule descriptions** (`because(...)`) so failures explain themselves.
- **Run with unit tests**: it's fast (bytecode analysis).

## In code

```java
@AnalyzeClasses(packages = "com.acme.shop", importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {

    @ArchTest
    static final ArchRule layers = layeredArchitecture().consideringAllDependencies()
        .layer("Api").definedBy("..api..")
        .layer("Application").definedBy("..application..")
        .layer("Domain").definedBy("..domain..")
        .layer("Persistence").definedBy("..persistence..")
        .whereLayer("Api").mayNotBeAccessedByAnyLayer()
        .whereLayer("Application").mayOnlyBeAccessedByLayers("Api")
        .whereLayer("Persistence").mayOnlyBeAccessedByLayers("Application");

    @ArchTest
    static final ArchRule domainIsFrameworkFree = noClasses().that().resideInAPackage("..domain..")
        .should().dependOnClassesThat().resideInAnyPackage("org.springframework..", "jakarta.persistence..")
        .because("domain logic must be testable without Spring or JPA");

    @ArchTest
    static final ArchRule noCycles = slices().matching("com.acme.shop.(*)..").should().beFreeOfCycles();

    @ArchTest
    static final ArchRule noLegacyDates = FreezingArchRule.freeze(
        noClasses().should().dependOnClassesThat().areAssignableTo(java.util.Date.class)
            .because("use java.time"));
}
```

## Pitfalls & production gotchas

- **Too many rules at once**, failing builds on day one; freeze and phase in.
- **Rules nobody understands**, so people add exceptions instead of fixing code.
- **Package structure that doesn't reflect the architecture**, making rules impossible to express.
- **Tests importing test classes** into the analysis (exclude them).

## Interview angle

> **How can you enforce architectural rules automatically?** With ArchUnit tests checking dependencies, layers, cycles and conventions on compiled classes in the build.
>
> **How do you introduce rules into a legacy codebase?** Freeze existing violations so only new ones fail, then reduce the frozen list over time.
>
> **What's a good first architecture rule?** Keeping the domain free of framework dependencies, and preventing package cycles.

## My notes

<p class="empty">Nothing here yet.</p>
