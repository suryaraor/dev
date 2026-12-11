---
layout: concept
track: sec
n: 4
slug: password-storage
title: "Storing Passwords Safely"
gist: "Never store passwords, only slow salted hashes (bcrypt or Argon2) with a DelegatingPasswordEncoder so you can upgrade later."
layers: [service, db]
permalink: /sec/password-storage/
---

<div class="intro" markdown="1">

**New to this? Start here.**

If your user table leaks (and breaches are common), what do attackers get? If you stored passwords as plain text or a fast hash like SHA-256, they get most of your users' passwords within hours, and since people reuse passwords, their email and bank accounts too.

The rule is simple: store only a **slow, salted, one-way hash** made with an algorithm designed for passwords (**bcrypt**, **Argon2** or **scrypt**). At login you hash what the user typed and compare. Spring Security's `PasswordEncoder` does this correctly, and its delegating version lets you move to stronger settings over time without forcing password resets.

**Words you'll meet below**

- **Hash**: a one-way function from input to a fixed-size value.
- **Salt**: random data added per password so identical passwords hash differently and precomputed tables are useless.
- **Work factor / cost**: how slow the hash is, tunable as hardware gets faster.
- **bcrypt / Argon2 / scrypt / PBKDF2**: password-hashing algorithms.
- **Credential stuffing**: trying leaked username and password pairs on other sites.
- **Pepper**: an extra secret kept outside the database, mixed into hashes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Password storage failures (LinkedIn's unsalted SHA-1 in 2012, among many) taught the industry this lesson painfully. OWASP's Password Storage Cheat Sheet recommends Argon2id, scrypt, bcrypt, or PBKDF2 for compliance needs. The long-term trend is away from passwords entirely: passkeys and identity providers.

**In this track.** It's the storage side of [authentication]({{ site.baseurl }}/sec/authentication/) and a classic [OWASP]({{ site.baseurl }}/sec/owasp-top-10/) item (cryptographic failures). [Secrets]({{ site.baseurl }}/sec/secrets-management/) like API keys deserve the same treatment when stored for verification.

**Where it shows up.** Any app with its own user table, `PasswordEncoder` beans, migrations from legacy systems with weak hashes, and security questionnaires asking "how are passwords stored?".

</details>

## The idea

- Use `PasswordEncoderFactories.createDelegatingPasswordEncoder()`: hashes are stored with a prefix like `{bcrypt}`, so you can switch the default algorithm and still verify old hashes.
- **Upgrade on login:** when a user logs in with an old-format hash, re-hash with the current algorithm (Spring's `UserDetailsPasswordService` does this).
- **Tune the cost** so one hash takes roughly 100 to 500 ms on your servers.
- **Length over complexity rules:** allow long passphrases, check against known-breached passwords (Have I Been Pwned's k-anonymity API), don't force periodic changes (NIST SP 800-63B).
- **bcrypt truncates at 72 bytes**; Argon2 doesn't.

## In code

```java
@Bean
PasswordEncoder passwordEncoder() {
    return PasswordEncoderFactories.createDelegatingPasswordEncoder();   // default bcrypt, verifies {noop}, {sha256}, {argon2}...
}

@Service
class Registration {
    private final PasswordEncoder encoder;
    private final UserRepository users;
    Registration(PasswordEncoder encoder, UserRepository users) { this.encoder = encoder; this.users = users; }

    void register(String email, String rawPassword) {
        if (breachedPasswords.isBreached(rawPassword)) throw new WeakPasswordException();
        users.save(new AppUser(email, encoder.encode(rawPassword)));     // {bcrypt}$2a$10$...
    }
}
```

```text
{bcrypt}$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy
   |      |  |  '-- 22-char salt + 31-char hash
   |      |  '-- cost 10 (2^10 rounds)
   |      '-- bcrypt version
   '-- encoder id used by DelegatingPasswordEncoder
```

## Pitfalls & production gotchas

- **Fast hashes** (MD5, SHA-1, SHA-256, even salted) are cracked at billions of guesses per second on GPUs.
- **Encrypting passwords** instead of hashing; anyone with the key gets them all back.
- **Logging passwords** in request logs or exception messages (login request bodies are a classic leak).
- **Cost set too high** turns login into a CPU denial-of-service vector; rate-limit logins.
- **Comparing hashes yourself** with `equals`; use the encoder's `matches`, which is constant-time.

## Interview angle

> **How should passwords be stored?** As slow, salted, one-way hashes with an algorithm designed for passwords: Argon2id, bcrypt or scrypt.
>
> **Why not SHA-256 with a salt?** It's too fast; attackers can try billions of guesses per second. Password hashes are deliberately slow and tunable.
>
> **How do you migrate from a weak hash?** Use a delegating encoder with prefixes and re-hash with the new algorithm at each user's next successful login.

## My notes

<p class="empty">Nothing here yet.</p>
