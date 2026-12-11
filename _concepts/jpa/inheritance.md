---
layout: concept
track: jpa
n: 17
slug: inheritance
title: "Inheritance Mapping Strategies"
gist: "Three ways to store a class hierarchy in tables, each trading query speed, nullability and normalization."
layers: [repository, db]
permalink: /jpa/inheritance/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Java classes inherit: a `CardPayment` and a `BankTransferPayment` are both kinds of `Payment`, sharing an amount and a date but with different extra fields. Tables have no inheritance, so JPA has to choose a layout.

It offers three: put everything in **one table** with a column saying which type each row is; give each class its **own table joined** to the parent's; or give each concrete class a **complete table of its own**. Each layout makes some queries cheap and others expensive. Often the best answer is to avoid entity inheritance and use composition.

**Words you'll meet below**

- **`SINGLE_TABLE`**: one table for the whole hierarchy, with a discriminator column.
- **`JOINED`**: a table per class, joined on the primary key.
- **`TABLE_PER_CLASS`**: a full table per concrete class; polymorphic queries use `UNION`.
- **Discriminator**: the column that records each row's subtype.
- **`@MappedSuperclass`**: shares fields and mappings with subclasses without being an entity itself.
- **Polymorphic query**: querying the parent type and getting back all subtypes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** This is one face of the object-relational mismatch, and Martin Fowler catalogued the same three patterns: single table, class table and concrete table inheritance. Modern designs often prefer composition, or a JSON column for type-specific attributes, over deep entity hierarchies.

**In this track.** It is part of the [ORM mapping problem]({{ site.baseurl }}/jpa/orm-basics/) and [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/). The strategy determines the SQL behind every [query]({{ site.baseurl }}/jpa/queries/) and whether [associations]({{ site.baseurl }}/jpa/relationships/) to the parent type can be foreign keys.

**Where it shows up.** Payment methods, notification channels, product types and documents. The usual regret is a five-level `JOINED` hierarchy that needs six joins to load one row.

</details>

## The idea

| Strategy | Tables | Polymorphic query | Subclass columns | Good for |
|---|---|---|---|---|
| `SINGLE_TABLE` (default) | 1 | Fast, no joins | Must be nullable | Few subtypes, few extra fields |
| `JOINED` | 1 + one per subclass | Joins every subtype table | Can be `NOT NULL` | Many subtype-specific fields, integrity matters |
| `TABLE_PER_CLASS` | One per concrete class | `UNION ALL` of all tables | `NOT NULL` | Rarely queried polymorphically |

`@MappedSuperclass` isn't a strategy for polymorphism; it just shares columns like `id`, `createdAt` and `version` across unrelated entities.

## In code

```java
@MappedSuperclass
public abstract class BaseEntity {
    @Id @GeneratedValue(strategy = GenerationType.SEQUENCE) protected Long id;
    @Version protected long version;
    @CreationTimestamp protected Instant createdAt;
}

@Entity
@Inheritance(strategy = InheritanceType.SINGLE_TABLE)
@DiscriminatorColumn(name = "method")
public abstract sealed class Payment extends BaseEntity permits CardPayment, BankTransfer {
    protected BigDecimal amount;
}

@Entity @DiscriminatorValue("CARD")
public final class CardPayment extends Payment { private String last4; private String network; }

@Entity @DiscriminatorValue("BANK")
public final class BankTransfer extends Payment { private String iban; }

// polymorphic: one query, no joins
List<Payment> recent = em.createQuery("select p from Payment p where p.createdAt > :t", Payment.class)
        .setParameter("t", since).getResultList();

// Java 21 pattern matching over the sealed hierarchy
String label = switch (payment) {
    case CardPayment c -> "Card ending " + c.getLast4();
    case BankTransfer b -> "Bank transfer";
};
```

## Pitfalls & production gotchas

- **`SINGLE_TABLE` and `NOT NULL`.** Subclass columns must be nullable at the database level; enforce them with check constraints keyed on the discriminator.
- **Deep `JOINED` hierarchies** make every load join many tables.
- **`TABLE_PER_CLASS` with `IDENTITY` ids** doesn't work, because ids must be unique across all tables.
- **Lazy proxies of the parent type** can't be cast to a subclass; use `Hibernate.unproxy()` or a typed query.
- **Changing strategy later** means a data migration. Choose deliberately.

## Interview angle

> **Compare the three JPA inheritance strategies.** Single table: fastest, nullable columns. Joined: normalized, joins on read. Table per class: no joins for concrete types, unions for polymorphic queries.
>
> **`@MappedSuperclass` vs `@Inheritance`?** A mapped superclass only shares mappings and can't be queried; `@Inheritance` creates a real entity hierarchy with polymorphic queries.
>
> **When would you avoid entity inheritance?** When composition, a type column or a JSON attributes column models the variation more simply.

## My notes

<p class="empty">Nothing here yet.</p>
