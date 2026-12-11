---
layout: concept
track: sec
n: 15
slug: injection
title: "Injection: SQL, Commands, LDAP & Templates"
gist: "Untrusted input changing the meaning of a query or command; defeated by parameterisation, not by escaping or blocklists."
layers: [controller, repository, db]
permalink: /sec/injection/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Injection** happens when user input is pasted into something that gets interpreted: a SQL query, a shell command, an LDAP filter, a template. If a user types `' OR '1'='1` into a login form and your code builds SQL with string concatenation, the input stops being data and becomes part of the query.

The fix is structural: keep code and data separate. **Parameterised queries** send the SQL and the values separately, so input can never change the query's structure. Every major data access tool in Java supports this, so injection today usually comes from a hand-built query or a native call where someone took a shortcut.

**Words you'll meet below**

- **SQL injection**: input altering a SQL statement.
- **Parameterised query / bind variable**: a placeholder (`?` or `:name`) filled with a value separately from the SQL text.
- **Command injection**: input reaching a shell command.
- **SpEL / template injection**: input evaluated as an expression or template.
- **Allowlist**: accepting only known-good values, such as a fixed set of sortable column names.
- **Second-order injection**: stored input that's later used unsafely.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Injection has been in the OWASP Top 10 since the list began; Log4Shell (2021) was an injection into a logging lookup. The universal fix is to never build interpreted strings from input: use APIs that separate code from data, and allowlist anything that must be dynamic (like identifiers).

**In this track.** It's an [OWASP Top 10]({{ site.baseurl }}/sec/owasp-top-10/) staple. On the data side see [JPA queries]({{ site.baseurl }}/jpa/queries/) and [validation]({{ site.baseurl }}/boot/validation/); output-side injection into HTML is [XSS]({{ site.baseurl }}/sec/xss/).

**Where it shows up.** Dynamic sort and filter parameters, native queries, reports with user-chosen columns, `Runtime.exec` for file conversions, and SpEL in annotations fed by input.

</details>

## The idea

- **SQL:** always bind values (`?`, `:name`, Criteria API, Spring Data derived queries). JPQL concatenation is as dangerous as SQL concatenation.
- **Identifiers can't be bound** (column names in `ORDER BY`, table names): map from an allowlist.
- **Commands:** avoid shells; use `ProcessBuilder` with an argument list (no `sh -c`), and validate inputs against strict patterns.
- **LDAP, XPath, NoSQL:** use their parameter or encoding APIs.
- **Expressions and templates:** never evaluate user input as SpEL, OGNL or a template; use `SimpleEvaluationContext` if you must evaluate.
- **Least privilege database users**: the app's user shouldn't be able to drop tables.

## In code

```java
// vulnerable: input becomes SQL
String sql = "select * from customer where email = '" + email + "'";

// safe: bound parameter
jdbc.query("select * from customer where email = ?", mapper, email);

@Query("select o from Order o where o.customer.id = :customerId and o.status = :status")
List<Order> find(@Param("customerId") long customerId, @Param("status") Status status);

// identifiers: allowlist, never pass through
private static final Map<String, String> SORTABLE = Map.of("created", "created_at", "total", "total_amount");
String column = Optional.ofNullable(SORTABLE.get(sortParam)).orElseThrow(BadRequestException::new);

// commands: argument list, no shell
new ProcessBuilder("pdftotext", "-layout", file.toString(), "-").start();   // not: sh -c "pdftotext " + name
```

## Pitfalls & production gotchas

- **"We escape quotes"**: escaping is fragile and database-specific; bind parameters instead.
- **Native queries built with `String.format`** for "just this one report".
- **`ORDER BY` from request parameters** passed straight into queries (also a performance risk).
- **Logging untrusted input** into systems that interpret it (Log4Shell's JNDI lookups); keep libraries patched.
- **Stored input reused later** in a dynamic query by a batch job (second-order injection).

## Interview angle

> **How do you prevent SQL injection?** Parameterised queries for values, allowlists for identifiers, and least-privilege database accounts.
>
> **Are JPA and JPQL immune to injection?** No; concatenating input into JPQL or native queries is just as vulnerable. Bind parameters.
>
> **How do you safely run an external command with user input?** Avoid the shell, pass arguments as a list, validate strictly, and run with minimal privileges.

## My notes

<p class="empty">Nothing here yet.</p>
