---
layout: concept
track: jpa
n: 2
slug: entity-mapping
title: "Entity Mapping & Identifiers"
gist: "Annotations map a class to a table and fields to columns; the primary key strategy decides how ids are generated."
layers: [repository, db]
permalink: /jpa/entity-mapping/
---

<div class="intro" markdown="1">

**New to this? Start here.**

To store an object, JPA has to know which table it goes into and which column each field becomes. You tell it with annotations: `@Entity` on the class, `@Id` on the primary key, `@Column` where names or constraints differ from the defaults.

The trickiest choice is the **identifier**. Every row needs a unique key, and the database or the application has to generate it. The strategy you choose affects performance (especially for bulk inserts) and how you implement `equals` and `hashCode`.

**Words you'll meet below**

- **Primary key**: the column that uniquely identifies a row.
- **`@GeneratedValue`**: let the database or Hibernate generate the id.
- **Sequence**: a database object that hands out increasing numbers; the preferred id source in PostgreSQL and Oracle.
- **Identity column**: an auto-increment column (`GENERATED ALWAYS AS IDENTITY`, MySQL `AUTO_INCREMENT`).
- **Embeddable**: a value object (like `Money` or `Address`) stored as columns of its owner's table.
- **Natural vs surrogate key**: a meaningful business key (an ISBN) vs a generated, meaningless one.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Choosing keys is one of the oldest debates in database design. Surrogate keys (generated numbers or UUIDs) are the norm in application databases; natural keys still matter as unique constraints. UUIDs make ids safe to generate anywhere, which is popular in distributed systems; time-ordered UUIDv7 keeps them index-friendly.

**In this track.** Entities are what the [persistence context]({{ site.baseurl }}/jpa/persistence-context/) tracks. The id strategy decides whether [batch inserts]({{ site.baseurl }}/jpa/batching/) are possible. [Associations]({{ site.baseurl }}/jpa/relationships/) are mappings between entities, and the columns themselves should be created by [migrations]({{ site.baseurl }}/jpa/schema-migrations/), not by Hibernate.

**Where it shows up.** Every table in your schema, and the surprise that `IDENTITY` ids quietly disable JDBC insert batching.

</details>

## The idea

- An entity needs `@Entity`, an `@Id`, and a no-argument constructor (it can be `protected`).
- **Id strategies:** `SEQUENCE` (best on PostgreSQL and Oracle; Hibernate can pre-allocate ids with `allocationSize`, enabling batching), `IDENTITY` (simple, but the row must be inserted to learn its id, which disables insert batching), `UUID` (`@UuidGenerator`, or `GenerationType.UUID`).
- **Enums:** always `@Enumerated(EnumType.STRING)`. The default `ORDINAL` stores positions, so reordering the enum corrupts data.
- **Value objects:** `@Embeddable` for multi-column values; records work as embeddables since Hibernate 6.2.
- **Auditing:** `@CreatedDate` / `@LastModifiedDate` via Spring Data auditing, or Hibernate's `@CreationTimestamp`.

## In code

```java
@Entity
@Table(name = "customer", uniqueConstraints = @UniqueConstraint(columnNames = "email"))
public class Customer {

    @Id
    @GeneratedValue(strategy = GenerationType.SEQUENCE, generator = "customer_seq")
    @SequenceGenerator(name = "customer_seq", sequenceName = "customer_seq", allocationSize = 50)
    private Long id;

    @Column(nullable = false, length = 120)
    private String email;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private Tier tier = Tier.STANDARD;

    @Embedded
    private Address address;

    protected Customer() { }                         // for JPA
    public Customer(String email) { this.email = email; }

    @Override public boolean equals(Object o) {
        return o instanceof Customer c && id != null && id.equals(c.id);
    }
    @Override public int hashCode() { return getClass().hashCode(); }   // stable before and after persist
}

@Embeddable
public record Address(String line1, String city, String zip) { }
```

The database sequence's `INCREMENT BY` must match `allocationSize` (50 here).

## Pitfalls & production gotchas

- **`EnumType.ORDINAL`** silently breaks when someone adds a value in the middle.
- **`equals`/`hashCode` on a generated id** that change after persist break `HashSet`s. Compare by id when non-null, and use a constant `hashCode`, as above, or use a natural key.
- **Lombok `@Data` on entities** generates `equals`, `hashCode` and `toString` over all fields, including lazy associations: surprise queries and infinite recursion.
- **`allocationSize` mismatch** with the sequence's increment causes duplicate-key errors or gaps.
- **Letting Hibernate create the schema** (`ddl-auto`) in shared environments; use [migrations]({{ site.baseurl }}/jpa/schema-migrations/).

## Interview angle

> **`IDENTITY` vs `SEQUENCE`?** Identity needs the insert to get the id, so Hibernate can't batch inserts; sequence lets Hibernate fetch ids in blocks.
>
> **How should you implement `equals` and `hashCode` for entities?** Based on a natural business key, or on the id when non-null with a constant `hashCode`; never on mutable fields or lazy associations.
>
> **Why `EnumType.STRING`?** Ordinals depend on declaration order; strings survive reordering.

## My notes

<p class="empty">Nothing here yet.</p>
