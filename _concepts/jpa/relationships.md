---
layout: concept
track: jpa
n: 5
slug: relationships
title: "Associations & Owning Sides"
gist: "Map object references as foreign keys; one side of each relationship owns the column and decides what is written."
layers: [repository, db]
permalink: /jpa/relationships/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Objects point to each other: an order has lines, a line belongs to an order, a student takes many courses. In the database these links are **foreign keys** and, for many-to-many, join tables.

JPA maps them with `@ManyToOne`, `@OneToMany`, `@OneToOne` and `@ManyToMany`. The subtle part is that a relationship you can navigate in both directions is still stored in **one** column, so one side has to be the **owning side**: the side JPA reads to decide what to write. Getting this wrong means changes that never reach the database.

**Words you'll meet below**

- **Foreign key**: a column that references another table's primary key.
- **Unidirectional / bidirectional**: navigable from one side only / from both sides.
- **Owning side**: the side whose field controls the foreign key; for one-to-many, the `@ManyToOne` side.
- **Inverse side**: the side with `mappedBy`; it mirrors the relationship but writes nothing.
- **Join table**: a table of id pairs that stores a many-to-many relationship.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Relationships are the heart of relational modelling, as entity-relationship diagrams show. In memory they are pointers in a [graph](https://suryarao.in/msds/ds/graphs/) of objects; in the database they are keys you [join](https://suryarao.in/msds/pds/joins/) on. ORMs bridge the two, and the bridge is where most of their complexity lives.

**In this track.** Associations come right after [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/). How they are loaded is [fetch types]({{ site.baseurl }}/jpa/fetch-types/) and the [N+1 problem]({{ site.baseurl }}/jpa/n-plus-one/); what happens to children when the parent is saved or deleted is [cascading & orphan removal]({{ site.baseurl }}/jpa/cascading-orphans/).

**Where it shows up.** Every domain model. The `@ManyToMany` that later needs an extra column ("enrolled on which date?") and has to be rebuilt as an entity is a rite of passage.

</details>

## The idea

- **`@ManyToOne`** is the workhorse and owns the foreign key. Make it `LAZY` (the default is `EAGER`).
- **`@OneToMany(mappedBy = "order")`** is the inverse side of that same relationship. Use it when you really navigate parent to children; otherwise a query is often better.
- A **unidirectional `@OneToMany`** without `mappedBy` makes Hibernate use a join table, or extra updates with `@JoinColumn`. Avoid it.
- **Keep both sides in sync** in memory with helper methods: the database only follows the owning side, but your objects should agree.
- **`@ManyToMany`**: fine for pure links; as soon as the link has data, model it as its own entity with two `@ManyToOne`s. Use `Set`, not `List`.

## In code

```java
@Entity
public class Order {
    @Id @GeneratedValue private Long id;

    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderLine> lines = new ArrayList<>();

    public void addLine(OrderLine line) {   // keep both sides in sync
        lines.add(line);
        line.setOrder(this);                // the owning side: this is what gets written
    }
    public void removeLine(OrderLine line) {
        lines.remove(line);
        line.setOrder(null);
    }
}

@Entity
public class OrderLine {
    @Id @GeneratedValue private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "order_id")
    private Order order;
}
```

## Pitfalls & production gotchas

- **Setting only the inverse side** (`order.getLines().add(line)` without `line.setOrder(order)`) saves a line with a null `order_id`.
- **Eager `@ManyToOne` and `@OneToOne` defaults** load half the database. Mark every to-one association `LAZY`.
- **Bidirectional `toString`, `equals` or JSON** recurse forever between parent and child.
- **Huge collections.** A `@OneToMany` with 50,000 children is loaded entirely when touched. Don't map it; query it with paging.
- **`@OneToOne` inverse side** can't be lazy without bytecode enhancement; prefer sharing the primary key with `@MapsId`.

## Interview angle

> **What is the owning side?** The side that holds the foreign key mapping; only its changes are written. In one-to-many it is the `@ManyToOne`.
>
> **What does `mappedBy` mean?** "This side is the inverse; the relationship is mapped by that field on the other entity."
>
> **When do you replace `@ManyToMany` with an entity?** When the link needs its own columns or lifecycle.

## My notes

<p class="empty">Nothing here yet.</p>
