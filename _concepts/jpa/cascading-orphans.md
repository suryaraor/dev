---
layout: concept
track: jpa
n: 16
slug: cascading-orphans
title: "Cascades & Orphan Removal"
gist: "Let operations on a parent flow to its children, and delete children that are removed from the parent's collection."
layers: [repository]
permalink: /jpa/cascading-orphans/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An order and its lines live and die together. When you save a new order, its new lines should be saved too; when you delete the order, the lines should go; when you remove a line from the order's list, that row should be deleted.

**Cascading** tells JPA to apply an operation on the parent (persist, merge, remove) to its children as well. **Orphan removal** tells it to delete a child as soon as it's taken out of the parent's collection. Used on the right relationships, they make aggregates easy to work with; used on the wrong ones, they delete data you didn't mean to.

**Words you'll meet below**

- **Cascade**: propagating an entity operation from parent to associated entities.
- **`CascadeType`**: `PERSIST`, `MERGE`, `REMOVE`, `REFRESH`, `DETACH` or `ALL`.
- **Orphan**: a child no longer referenced by its parent.
- **`orphanRemoval = true`**: delete orphans automatically.
- **Aggregate**: a cluster of objects treated as one unit for changes, with one root (the order, not the line).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The aggregate is a key idea from domain-driven design: one root entity guards the consistency of everything inside it, and outside code goes through the root. Database `ON DELETE CASCADE` foreign keys express the same ownership at the storage level.

**In this track.** Cascades apply to [associations]({{ site.baseurl }}/jpa/relationships/), usually on the inverse `@OneToMany` side of a parent. They run during the [persistence context]({{ site.baseurl }}/jpa/persistence-context/) operations and are applied at [flush]({{ site.baseurl }}/jpa/dirty-checking/). Deleting through cascades is row by row, which matters for [batching]({{ site.baseurl }}/jpa/batching/).

**Where it shows up.** Orders and lines, invoices and items, documents and attachments, and the incident where `CascadeType.ALL` on a `@ManyToOne` deleted a customer along with an order.

</details>

## The idea

- Put cascades on the **parent's** side of a parent-child relationship (`@OneToMany(mappedBy = ..., cascade = ALL, orphanRemoval = true)`), where the child cannot exist without the parent.
- **Never** cascade from child to parent (`@ManyToOne(cascade = ...)`) or across aggregates (`Order` to `Customer`, `Order` to `Product`).
- `orphanRemoval` deletes children removed from the collection; `CascadeType.REMOVE` only deletes them when the parent is deleted.
- Removal through JPA loads and deletes each child individually (so callbacks and further cascades run). For large child sets, a database `ON DELETE CASCADE` plus a bulk delete is far cheaper.

## In code

```java
@Entity
public class Order {
    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<OrderLine> lines = new ArrayList<>();

    @ManyToOne(fetch = FetchType.LAZY)        // NO cascade: customers outlive orders
    private Customer customer;

    public void removeLine(long lineId) {
        lines.removeIf(l -> l.getId().equals(lineId));   // orphanRemoval -> DELETE at flush
    }
}

@Transactional
public long create(CreateOrder cmd) {
    Order o = new Order(customers.getReferenceById(cmd.customerId()));   // proxy, no SELECT
    cmd.lines().forEach(l -> o.addLine(new OrderLine(l.sku(), l.qty())));
    return orders.save(o).getId();               // persist cascades to every line
}
```

## Pitfalls & production gotchas

- **Cascade on `@ManyToOne` or `@ManyToMany`.** Removing one order removes the shared customer or tag, and every other row that referenced it fails or vanishes.
- **Replacing the collection** (`order.setLines(newList)`) with `orphanRemoval` throws "A collection with cascade=all-delete-orphan was no longer referenced". Clear and add to the existing collection instead.
- **Moving a child to another parent** with orphan removal deletes it. Model the move explicitly.
- **Cascading deletes of thousands of children** run thousands of `DELETE` statements.

## Interview angle

> **`CascadeType.REMOVE` vs `orphanRemoval`?** Remove deletes children when the parent is deleted; orphan removal also deletes a child as soon as it leaves the collection.
>
> **Where should cascades go?** From an aggregate root to the entities it owns; never to shared or independent entities.
>
> **Why might you prefer `ON DELETE CASCADE` in the database?** One statement instead of loading and deleting every child.

## My notes

<p class="empty">Nothing here yet.</p>
