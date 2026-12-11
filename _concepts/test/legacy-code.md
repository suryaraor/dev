---
layout: concept
track: test
n: 20
slug: legacy-code
title: "Getting Legacy Code Under Test"
gist: "Pin current behaviour with characterisation tests, find seams to break dependencies, and refactor in small, safe steps."
layers: [service]
permalink: /test/legacy-code/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Legacy code is code without tests," as Michael Feathers put it. You need to change a 3,000-line service class with no tests, static calls to the database, `new` everywhere, and behaviour nobody fully understands. Changing it is risky; writing tests for it seems impossible because it can't be instantiated without the whole world.

The way in is systematic. First, **characterisation tests** capture what the code does *now*, right or wrong, so you notice any change. Then you find **seams**, places where you can substitute behaviour without editing much (a constructor parameter, an overridable method), and use small, mechanical refactorings to break dependencies until the code you're changing can be tested properly.

**Words you'll meet below**

- **Legacy code**: code without tests (in Feathers' sense), regardless of age.
- **Characterisation test**: a test that records current behaviour as the expected result.
- **Seam**: a place where behaviour can be changed without editing that place.
- **Sprout method / class**: adding new logic in new, tested code called from the old code.
- **Extract and override**: moving a dependency call into a method a test subclass can override.
- **Approval / golden master testing**: comparing complex output with an approved snapshot.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Michael Feathers' *Working Effectively with Legacy Code* (2004) remains the reference. Approval testing tools (ApprovalTests) make characterisation of complex outputs practical; modern IDE refactorings make dependency-breaking steps safe.

**In this track.** Characterisation is the starting point; then [TDD]({{ site.baseurl }}/test/tdd/) for new behaviour, [fakes]({{ site.baseurl }}/test/test-doubles/) behind new seams, [architecture tests]({{ site.baseurl }}/test/architecture-tests/) with frozen violations to stop further decay. At system level, the [strangler fig]({{ site.baseurl }}/micro/decomposition/) applies the same thinking.

**Where it shows up.** Old Java EE services, giant Spring `@Service` classes, report generators, and any "nobody dares touch this" module.

</details>

## The idea

1. **Identify the change point**: what exactly must change.
2. **Find test points**: where you can observe the effect (return values, database writes, output).
3. **Break dependencies** with safe, mechanical refactorings: parameterise constructor, extract interface, extract and override, wrap statics in instance methods.
4. **Write characterisation tests**: call the code, assert whatever it returns now (even if it looks wrong); for big outputs use golden-master snapshots.
5. **Make the change** with tests in place, ideally test-first.
6. **Sprout** new behaviour into new, clean, tested classes instead of growing the old method.

## In code

```java
// before: untestable, static calls and hidden time
public class InvoiceGenerator {
    public String generate(long orderId) {
        Order o = LegacyDao.loadOrder(orderId);                 // static DB access
        LocalDate today = LocalDate.now();                      // hidden time
        return InvoiceFormatter.format(o, today);
    }
}

// step 1: seams via constructor parameters, keeping the old constructor for existing callers
public class InvoiceGenerator {
    private final Function<Long, Order> loader;
    private final Clock clock;
    public InvoiceGenerator() { this(LegacyDao::loadOrder, Clock.systemDefaultZone()); }
    InvoiceGenerator(Function<Long, Order> loader, Clock clock) { this.loader = loader; this.clock = clock; }
    public String generate(long orderId) {
        return InvoiceFormatter.format(loader.apply(orderId), LocalDate.now(clock));
    }
}

// step 2: characterisation (golden master) test pins today's output before changing anything
@Test
void invoiceOutputIsUnchanged() throws Exception {
    var gen = new InvoiceGenerator(id -> TestOrders.legacySample(), Clock.fixed(Instant.parse("2026-12-10T00:00:00Z"), UTC));
    String expected = Files.readString(Path.of("src/test/resources/golden/invoice-981.txt"));
    assertThat(gen.generate(981L)).isEqualTo(expected);
}
```

## Pitfalls & production gotchas

- **Big-bang rewrites** "because it's untestable".
- **"Fixing" behaviour while characterising**: record it first, change it deliberately later.
- **Unsafe refactorings without tests**; stick to mechanical, IDE-supported steps until tests exist.
- **Adding more code to the giant method** instead of sprouting new classes.
- **Golden masters with unstable data** (timestamps, random ids) that fail every run.

## Interview angle

> **How do you start testing untested legacy code?** Characterisation tests to pin current behaviour, then break dependencies at seams with small safe refactorings, then change with tests in place.
>
> **What is a seam?** A place where you can change behaviour without editing the code there, such as a constructor parameter or an overridable method.
>
> **What is a sprout method?** Writing new behaviour in a new, tested method or class and calling it from the legacy code, instead of growing the legacy code.

## My notes

<p class="empty">Nothing here yet.</p>
