---
layout: concept
track: boot
n: 4
slug: auto-configuration
title: "Auto-Configuration & Starters"
gist: "Spring Boot registers sensible beans for whatever is on the classpath, and backs off as soon as you define your own."
layers: [container]
permalink: /boot/auto-configuration/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A Spring application needs dozens of supporting objects before it can do anything useful: a web server, a JSON converter, a database connection pool, a transaction manager. Before Spring Boot, you configured each one yourself.

**Auto-configuration** does it for you. When Boot starts, it looks at what is on the classpath and in your settings. If it sees the PostgreSQL driver and a database URL, it creates a connection pool. If it sees Spring MVC, it starts Tomcat. **Starters** are dependency bundles (like `spring-boot-starter-web`) that put the right libraries on the classpath so this can happen.

**Words you'll meet below**

- **Starter**: a dependency that pulls in a coherent set of libraries, such as `spring-boot-starter-data-jpa`.
- **Auto-configuration class**: a `@Configuration` class shipped inside Boot that is applied only when its conditions hold.
- **Condition**: an annotation such as `@ConditionalOnClass` or `@ConditionalOnMissingBean` that decides whether configuration applies.
- **Back off**: when Boot skips its default because you defined your own bean.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Convention over configuration" came from Ruby on Rails: sensible defaults that you override only when needed. Spring Boot (2014) brought it to Spring and is the main reason Spring stayed the dominant Java framework as microservices took off. Quarkus and Micronaut follow the same idea.

**In this track.** It is built on plain [`@Configuration` classes]({{ site.baseurl }}/boot/component-scan/) and [dependency injection]({{ site.baseurl }}/boot/ioc-di/), guarded by conditions. Most conditions read the [externalized configuration]({{ site.baseurl }}/boot/externalized-config/), and many depend on [profiles]({{ site.baseurl }}/boot/profiles/). Every later concept (MVC, JPA, [Actuator]({{ site.baseurl }}/boot/actuator/), [caching]({{ site.baseurl }}/boot/caching/)) arrives through a starter and an auto-configuration.

**Where it shows up.** Every Boot app, and every "why is this bean here?" or "why isn't it?" debugging session. When your team writes a shared library, writing your own auto-configuration is how you ship it as a starter.

</details>

## The idea

Boot lists its auto-configuration classes in `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` inside each jar. At startup each class is evaluated against its conditions:

- `@ConditionalOnClass(DataSource.class)`: only if the class is on the classpath.
- `@ConditionalOnMissingBean`: only if you haven't defined one. **This is the back-off rule.**
- `@ConditionalOnProperty("spring.cache.type")`: only if a property is set.
- `@ConditionalOnWebApplication`, `@ConditionalOnBean` and others.

User configuration is processed first, so your beans always win.

## In code

See what was applied and why:

```bash
java -jar app.jar --debug          # prints the CONDITIONS EVALUATION REPORT
# or, with Actuator: GET /actuator/conditions
```

Replace one default by defining your own bean:

```java
@Bean
DataSource dataSource() {                  // Boot's DataSourceAutoConfiguration now backs off
    HikariDataSource ds = new HikariDataSource();
    ds.setJdbcUrl(System.getenv("DB_URL"));
    ds.setMaximumPoolSize(20);
    return ds;
}
```

Switch one off entirely:

```java
@SpringBootApplication(exclude = DataSourceAutoConfiguration.class)
```

Your own auto-configuration for a shared library:

```java
@AutoConfiguration
@ConditionalOnClass(AuditClient.class)
@EnableConfigurationProperties(AuditProperties.class)
public class AuditAutoConfiguration {
    @Bean @ConditionalOnMissingBean
    AuditClient auditClient(AuditProperties props) { return new AuditClient(props.url()); }
}
```

## Pitfalls & production gotchas

- **A dependency changes behaviour.** Adding a library that happens to bring `spring-boot-starter-data-redis` can suddenly make Boot try to connect to Redis at startup. Read the conditions report.
- **Overriding too much.** Defining your own `DataSource` also drops Boot's property binding for it, so `spring.datasource.hikari.*` no longer applies. Often a property is enough.
- **Mixed versions.** Let the Spring Boot BOM (parent POM or the Gradle plugin) manage versions; hand-picked versions of Spring or Hibernate are a common cause of `NoSuchMethodError`.

## Interview angle

> **How does Spring Boot auto-configuration work?** Conditional `@Configuration` classes listed in an imports file; conditions check the classpath, existing beans and properties; user beans take priority.
>
> **How do you find out why a bean was or wasn't created?** `--debug` for the conditions report, or `/actuator/conditions`.
>
> **What is a starter?** A dependency-only module that brings a consistent set of libraries; the behaviour comes from auto-configuration.

## My notes

<p class="empty">Nothing here yet.</p>
