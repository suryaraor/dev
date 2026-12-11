---
layout: concept
track: test
n: 10
slug: data-layer-tests
title: "Testing Repositories & SQL"
gist: "Run repository tests against the real database engine, check the queries Hibernate actually issues, and test migrations too."
layers: [repository, db]
permalink: /test/data-layer-tests/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Repository code is where many production bugs hide: a JPQL query with a wrong join, a native query that only works on H2, an N+1 problem nobody noticed, a missing index that makes the query time out at scale, a migration that fails on real data. None of these show up in unit tests with mocked repositories.

**`@DataJpaTest`** starts just the persistence layer (entities, repositories, the `DataSource`, Flyway), and paired with a **PostgreSQL container** it runs your actual queries against your actual database engine. Add assertions on the number of SQL statements and you catch N+1 regressions before they reach production.

**Words you'll meet below**

- **`@DataJpaTest`**: a slice with JPA, repositories and the database, transactional by default.
- **`@JdbcTest` / `@DataJdbcTest`**: equivalent slices for JDBC and Spring Data JDBC.
- **`TestEntityManager`**: helper for persisting test data and flushing.
- **Flush and clear**: forcing SQL to run and emptying the persistence context, so reads hit the database.
- **Statement counting**: asserting how many queries a method issues (Hibernate statistics, datasource-proxy).
- **Migration test**: running Flyway or Liquibase against a real database in tests.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The shift from in-memory databases to real ones in containers is one of the biggest improvements in Java testing over the last decade; Spring Boot's `@ServiceConnection` makes it nearly configuration-free.

**In this track.** Uses [Testcontainers]({{ site.baseurl }}/test/testcontainers/) and [test data builders]({{ site.baseurl }}/test/test-data/); fits into [Spring Boot test]({{ site.baseurl }}/test/spring-boot-tests/) strategy. What to look for comes from the JPA track: [N+1]({{ site.baseurl }}/jpa/n-plus-one/), [queries]({{ site.baseurl }}/jpa/queries/), [migrations]({{ site.baseurl }}/jpa/schema-migrations/), and the DB track's [query plans]({{ site.baseurl }}/db/query-plans/).

**Where it shows up.** `*RepositoryIT` classes, regressions in query counts, migrations that break in staging, and native queries that "worked in tests".

</details>

## The idea

- **Real database engine** via Testcontainers; disable the embedded replacement (`@AutoConfigureTestDatabase(replace = NONE)` is implied when using `@ServiceConnection`).
- **Flyway runs in tests**, so migrations are exercised on every build.
- **Flush and clear** before reading back, or you only test the first-level cache.
- **Assert query counts** for important use cases to guard against N+1.
- **Test constraints**: a duplicate insert should fail with `DataIntegrityViolationException`.
- **`@DataJpaTest` rolls back each test**; for tests involving commit behaviour, use a full integration test.

## In code

```java
@DataJpaTest
@Import(TestcontainersConfig.class)              // PostgreSQL container with @ServiceConnection
class OrderRepositoryIT {
    @Autowired OrderRepository orders;
    @Autowired TestEntityManager em;
    @Autowired EntityManagerFactory emf;

    @Test
    void findsOpenOrdersWithLinesInOneQuery() {
        var customer = em.persist(TestData.customer("c-42"));
        em.persist(TestData.order(customer).status(OPEN).line("TEA-001", 2).build());
        em.persist(TestData.order(customer).status(OPEN).line("CUP-003", 1).build());
        em.persist(TestData.order(customer).status(SHIPPED).build());
        em.flush(); em.clear();                                       // read from the database, not the cache

        Statistics stats = emf.unwrap(SessionFactory.class).getStatistics();
        stats.setStatisticsEnabled(true); stats.clear();

        List<Order> open = orders.findOpenWithLines(customer.getId());

        assertThat(open).hasSize(2).allSatisfy(o -> assertThat(o.getLines()).isNotEmpty());
        assertThat(stats.getPrepareStatementCount()).isEqualTo(1);    // fetch join, no N+1
    }

    @Test
    void emailIsUnique() {
        em.persistAndFlush(TestData.customer("c-1").email("pat@example.com"));
        assertThatThrownBy(() -> em.persistAndFlush(TestData.customer("c-2").email("pat@example.com")))
            .isInstanceOf(ConstraintViolationException.class);       // Hibernate's, below Spring's translation
    }
}
```

## Pitfalls & production gotchas

- **H2 hiding dialect issues** (JSONB, `ON CONFLICT`, window functions, case sensitivity).
- **Reading back from the persistence context**, so the test never touches SQL.
- **Repository tests with mocked repositories** (testing nothing).
- **Tiny datasets**, so performance problems never appear; add targeted tests or explain-plan checks for critical queries.
- **Migrations only tested in staging**.

## Interview angle

> **How do you test a Spring Data repository?** `@DataJpaTest` against the real database engine in a container, with flush/clear before reading back and assertions on results (and query counts where it matters).
>
> **Why not H2?** Its SQL and behaviour differ from PostgreSQL, so tests can pass while production queries fail.
>
> **How can tests catch N+1 problems?** By asserting the number of SQL statements a use case executes, using Hibernate statistics or a datasource proxy.

## My notes

<p class="empty">Nothing here yet.</p>
