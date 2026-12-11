---
layout: concept
track: boot
n: 11
slug: validation
title: "Bean Validation"
gist: "Declare the rules on the data with annotations, and Spring rejects bad input before your code runs."
layers: [controller, service]
permalink: /boot/validation/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Every request your API receives might be wrong: a missing email, a negative quantity, a date in the past. Checking each field by hand with `if` statements is repetitive and easy to forget.

**Bean Validation** lets you write the rules as annotations on the fields themselves: `@NotBlank`, `@Email`, `@Positive`. Mark the controller parameter with `@Valid` and Spring checks the object before calling your method. If anything fails, the request is rejected with a `400 Bad Request` listing what was wrong.

**Words you'll meet below**

- **Constraint**: one rule, written as an annotation such as `@Size(max = 100)`.
- **Jakarta Bean Validation**: the standard API (formerly `javax.validation`); Hibernate Validator implements it.
- **`@Valid`**: "validate this object, and cascade into its nested objects".
- **`@Validated`**: Spring's annotation that switches on method-level validation and validation groups.
- **`MethodArgumentNotValidException`**: what Spring throws when a `@Valid @RequestBody` fails.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Input validation is the first line of defence in any system that accepts outside data, and a core OWASP recommendation. Bean Validation (JSR 303, now Jakarta Validation 3) is the Java standard, used by Spring, Jakarta EE, Quarkus and Hibernate itself. On the frontend, the same rules are often mirrored for instant feedback, but the server must always re-check.

**In this track.** It runs during argument resolution in the [request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/), and its failures are shaped into responses by [`@ControllerAdvice`]({{ site.baseurl }}/boot/exception-handling/). The same annotations validate [`@ConfigurationProperties`]({{ site.baseurl }}/boot/externalized-config/) at startup and JPA entities before insert (see [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/)).

**Where it shows up.** Every form submission and every public API, plus config validation that turns a typo into a clear startup failure instead of a 3 a.m. surprise.

</details>

## The idea

- Add `spring-boot-starter-validation` (it is not included in the web starter).
- `@Valid` on a `@RequestBody` validates the body; a failure throws `MethodArgumentNotValidException`, returned as `400`.
- `@Validated` on a class enables validation of plain method parameters, such as `@PathVariable @Min(1) long id` (Spring 6.1+ validates controller method parameters natively).
- Use **nested** `@Valid` for collections and child objects, and **custom constraints** for domain rules.
- Validation checks shape (is it a valid email?). Business rules that need the database (is this email already taken?) belong in the service.

## In code

```java
public record SignUp(
        @NotBlank @Size(max = 80) String name,
        @NotBlank @Email String email,
        @NotNull @Past LocalDate birthDate,
        @Valid @NotNull Address address) { }

public record Address(@NotBlank String line1, @Pattern(regexp = "\\d{5}") String zip) { }

@PostMapping("/users")
ResponseEntity<UserView> signUp(@Valid @RequestBody SignUp req) { /* runs only if valid */ }
```

A custom constraint:

```java
@Target(FIELD) @Retention(RUNTIME)
@Constraint(validatedBy = SkuValidator.class)
public @interface ValidSku {
    String message() default "must be a valid SKU";
    Class<?>[] groups() default {};
    Class<? extends Payload>[] payload() default {};
}

class SkuValidator implements ConstraintValidator<ValidSku, String> {
    public boolean isValid(String v, ConstraintValidatorContext ctx) {
        return v == null || v.matches("[A-Z]{3}-\\d{4}");   // null handled by @NotNull
    }
}
```

## Pitfalls & production gotchas

- **Forgot the starter.** Without `spring-boot-starter-validation`, `@Valid` is silently ignored.
- **Forgot `@Valid` on a nested object or list.** Its fields are never checked.
- **`@NotNull` vs `@NotEmpty` vs `@NotBlank`.** Not null / not null and size > 0 / not null and has a non-whitespace character.
- **Leaking internals.** The default error body can include class and field paths; shape it with a `ProblemDetail` (see [exception handling]({{ site.baseurl }}/boot/exception-handling/)).
- **Validating entities as API input.** Separate API DTOs from JPA entities; their rules differ.

## Interview angle

> **`@Valid` vs `@Validated`?** `@Valid` is the Jakarta standard and triggers cascading validation. `@Validated` is Spring's: it enables method-level validation on a bean and supports validation groups.
>
> **What happens when validation fails on a request body?** `MethodArgumentNotValidException`, mapped to 400; customise it in a `@ControllerAdvice`.
>
> **How do you validate a rule like "end date after start date"?** A class-level custom constraint, or a check in the service.

## My notes

<p class="empty">Nothing here yet.</p>
