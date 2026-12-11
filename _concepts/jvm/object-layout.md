---
layout: concept
track: jvm
n: 4
slug: object-layout
title: "Object Layout & Memory Footprint"
gist: "Every object carries a header and padding; boxing, wrappers and pointers make data structures far bigger than their fields suggest."
layers: [container]
permalink: /jvm/object-layout/
---

<div class="intro" markdown="1">

**New to this? Start here.**

How much memory does an `Integer` take? Four bytes for the number, you might think. In reality, about 16 bytes: every Java object carries a **header** (identity hash, lock state, GC age, a pointer to its class), and objects are padded to multiples of 8 bytes. A `List<Integer>` of a million numbers uses roughly 20 MB where an `int[]` uses 4 MB.

This rarely matters for a single object, but it dominates when you hold millions of them in a cache or load a big result set into memory. Knowing the layout helps you estimate memory and pick leaner structures.

**Words you'll meet below**

- **Object header**: per-object metadata, the mark word and class pointer, usually 12 bytes.
- **Mark word**: header bits for identity hash code, locking and GC age.
- **Compressed oops**: 32-bit object references on heaps under 32 GB, saving memory.
- **Padding / alignment**: rounding object sizes up to a multiple of 8 bytes.
- **Boxing**: wrapping a primitive (`int`) in an object (`Integer`).
- **Shallow vs retained size**: an object's own size / the memory freed if it were collected.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Memory layout is where high-level languages meet hardware: cache lines, pointer chasing and allocation rates decide real performance. Project Lilliput's compact object headers (8 bytes, available from Java 24/25) and Project Valhalla's value classes are reshaping Java's costs; C# structs and Rust's inline types show where this is heading.

**In this track.** Footprint drives [heap]({{ site.baseurl }}/jvm/memory-areas/) size and [GC]({{ site.baseurl }}/jvm/gc-basics/) work; retained size is what [heap dump]({{ site.baseurl }}/jvm/heap-dumps/) tools report. Boxing costs connect to [generics]({{ site.baseurl }}/java/generics/), which can't hold primitives.

**Where it shows up.** Sizing in-memory caches (see [caching]({{ site.baseurl }}/boot/caching/)), loading large JPA result sets (each entity plus its snapshot, see [dirty checking]({{ site.baseurl }}/jpa/dirty-checking/)), and choosing primitive collections for hot numeric code.

</details>

## The idea

Typical 64-bit HotSpot with compressed oops (heap under 32 GB):

| Thing | Size |
|---|---|
| Object header | 12 bytes (8 mark + 4 class pointer) |
| Empty object | 16 bytes (with padding) |
| `Integer`, `Long` | 16 bytes, plus a 4-byte reference to it |
| `int[1000]` | 16 + 4000 = about 4 KB |
| `ArrayList<Integer>` of 1000 | about 20 KB |
| `HashMap` entry | about 32 bytes plus key and value objects |
| `String` "hello" | about 48 bytes (object + byte array, compact strings) |

Ways to slim down: primitive arrays or primitive collections (Eclipse Collections, fastutil), fewer wrapper objects, `EnumMap`/`EnumSet`, avoiding per-row entity overhead with projections, and keeping heaps under 32 GB so compressed oops stay on.

## In code

```java
// JOL (Java Object Layout) shows the real layout
System.out.println(ClassLayout.parseClass(Order.class).toPrintable());
System.out.println(GraphLayout.parseInstance(cache).totalSize());     // deep size of a structure
```

```text
com.acme.Order object internals:
OFF  SZ          TYPE DESCRIPTION        VALUE
  0   8               (object header: mark)
  8   4               (object header: class)
 12   4           int Order.qty
 16   8          long Order.id
 24   4    BigDecimal Order.total
 28   4        String Order.sku
Instance size: 32 bytes
```

## Pitfalls & production gotchas

- **Boxed collections** of numbers use four to five times more memory than primitive arrays.
- **Heaps just over 32 GB** lose compressed oops, so a 34 GB heap can hold *less* than a 31 GB one.
- **Caches sized by entry count** instead of memory; one large value can blow the budget.
- **`String` duplication**: many identical strings (status codes, country names) from parsing; G1's `-XX:+UseStringDeduplication` or interning helps for large volumes.
- **Estimating by fields** underestimates; measure with JOL or a heap dump.

## Interview angle

> **How big is an empty Java object?** About 16 bytes on 64-bit HotSpot with compressed class pointers: a 12-byte header plus padding.
>
> **What are compressed oops?** 32-bit references scaled by 8 to address up to 32 GB of heap, saving memory and cache space.
>
> **Shallow vs retained size?** Shallow is the object's own bytes; retained includes everything only reachable through it.

## My notes

<p class="empty">Nothing here yet.</p>
