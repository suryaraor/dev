---
layout: concept
track: db
n: 1
slug: relational-model
title: "The Relational Model, Keys & Constraints"
gist: "Data as tables of rows with keys, and constraints that let the database itself guarantee your data stays valid."
layers: [db]
permalink: /db/relational-model/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A relational database stores data in **tables**: each row is one thing (a customer, an order), each column one attribute. Rows refer to each other through **keys**: an order row holds its customer's id. Queries combine tables by matching those keys.

The part developers often underuse is **constraints**: rules the database enforces on every write, no matter which application, script or migration makes it. `NOT NULL`, `UNIQUE`, `FOREIGN KEY` and `CHECK` constraints turn "we validate that in the service" into a guarantee. Application validation gives nice error messages; constraints guarantee correctness, even under concurrency and bugs.

**Words you'll meet below**

- **Relation / table, tuple / row, attribute / column**: the formal and everyday names.
- **Primary key**: the column(s) uniquely identifying each row.
- **Surrogate vs natural key**: a generated id / a real-world unique value like an ISBN.
- **Foreign key**: a column referencing another table's key, enforced by the database.
- **Constraint**: a rule the database enforces (`NOT NULL`, `UNIQUE`, `CHECK`, `FOREIGN KEY`, `EXCLUDE`).
- **Referential integrity**: every foreign key points at a row that exists.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Edgar Codd's relational model (1970) underpins PostgreSQL, Oracle, SQL Server and MySQL, and its ideas (declarative queries, data independence) survived every "SQL is dead" wave. Data science works with the same idea as tidy data and joins (see [tidy data](https://suryarao.in/msds/pds/tidy-data/) and [joins](https://suryarao.in/msds/pds/joins/)).

**In this track.** It leads to [normalization]({{ site.baseurl }}/db/normalization/), [joins]({{ site.baseurl }}/db/sql-joins/) and [indexes]({{ site.baseurl }}/db/indexes/), which make key lookups fast. On the Java side, [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/) and [relationships]({{ site.baseurl }}/jpa/relationships/) map these structures to objects.

**Where it shows up.** Every schema you design, [Flyway migrations]({{ site.baseurl }}/jpa/schema-migrations/) adding constraints, and bugs where duplicates or orphan rows appear because "the app checks that".

</details>

## The idea

- **Every table gets a primary key.** Surrogate keys (`bigint` identity or UUID) are the usual choice; keep natural keys as `UNIQUE` constraints.
- **Foreign keys on every reference**, with a deliberate `ON DELETE` (usually `RESTRICT`; `CASCADE` only for true ownership).
- **`NOT NULL` by default**; allow null only where "unknown" is a real state.
- **`UNIQUE` for business rules** like "one account per email" (a check-then-insert in code races; a constraint doesn't).
- **`CHECK`** for simple invariants (`quantity > 0`, valid status values).
- **Index foreign key columns** in PostgreSQL; it doesn't do it automatically.

## In code

```sql
create table customer (
  id          bigint generated always as identity primary key,
  email       text not null,
  full_name   text not null,
  created_at  timestamptz not null default now(),
  constraint customer_email_uk unique (email)
);

create table purchase_order (
  id           bigint generated always as identity primary key,
  customer_id  bigint not null references customer (id) on delete restrict,
  status       text   not null check (status in ('OPEN', 'PAID', 'SHIPPED', 'CANCELLED')),
  total        numeric(12,2) not null check (total >= 0),
  created_at   timestamptz not null default now()
);
create index purchase_order_customer_ix on purchase_order (customer_id);
```

```java
// let the constraint decide, translate the error
try { customers.save(new Customer(email, name)); }
catch (DataIntegrityViolationException e) { throw new EmailAlreadyRegisteredException(email); }
```

## Pitfalls & production gotchas

- **Uniqueness only in code** (`existsByEmail` then `save`): two concurrent requests both pass the check.
- **No foreign keys "for performance"** leads to orphans and corrupt reports; the cost is small with indexes.
- **`ON DELETE CASCADE` everywhere** turns one delete into a surprise mass delete.
- **Nullable everything** pushes null handling into every query and every line of Java.
- **Case-sensitive uniqueness** on emails; use `citext` or a unique index on `lower(email)`.

## Interview angle

> **Primary key vs unique constraint?** Both enforce uniqueness; a table has one primary key (not null, the row's identity) and can have many unique constraints.
>
> **Why enforce rules in the database if the app validates?** Constraints hold under concurrency, bugs, scripts and other applications; app validation is for user-friendly messages.
>
> **Surrogate or natural keys?** Usually surrogate primary keys plus unique constraints on natural keys, because natural keys change and are often composite.

## My notes

<p class="empty">Nothing here yet.</p>
