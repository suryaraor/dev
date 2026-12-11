---
layout: concept
track: sec
n: 19
slug: tls
title: "TLS, HTTPS & Mutual TLS"
gist: "Encryption and server identity for every connection, certificates and trust stores in Java, and mTLS when services must prove their identity too."
layers: [client, container]
permalink: /sec/tls/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**TLS** (the protocol behind HTTPS) gives a connection three things: **encryption** (no one on the network can read it), **integrity** (no one can change it undetected), and **server authentication** (a certificate proves you're talking to the real `api.acme.com`, not an impostor).

Today it's expected on every connection, not just public websites: between the load balancer and your service, between services, to the database, to Kafka. In Java you'll meet it as keystores, trust stores and "PKIX path building failed" errors. **Mutual TLS** goes further: the client presents a certificate too, so both sides authenticate each other.

**Words you'll meet below**

- **Certificate**: a public key plus identity, signed by a certificate authority (CA).
- **CA / chain of trust**: authorities whose signatures clients trust, via intermediate certificates.
- **Keystore / trust store**: where Java keeps its own key and certificate / the CAs it trusts.
- **TLS termination**: where TLS is decrypted (load balancer, ingress, or the app).
- **mTLS**: mutual TLS, both client and server present certificates.
- **SNI / SAN**: the hostname requested in the handshake / the names a certificate is valid for.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Let's Encrypt made certificates free and automated; TLS 1.3 made handshakes faster and removed weak options. Inside clusters, service meshes (Istio, Linkerd) automate mTLS between services, and zero-trust networking assumes the internal network is hostile. Certificate lifetimes are shrinking (towards 47 days by 2029), making automation mandatory.

**In this track.** TLS protects tokens and cookies in transit ([sessions vs tokens]({{ site.baseurl }}/sec/sessions-vs-tokens/)), HSTS enforces it ([security headers]({{ site.baseurl }}/sec/security-headers/)), keys are [secrets]({{ site.baseurl }}/sec/secrets-management/). Container and mesh setup appears in later tracks.

**Where it shows up.** Spring Boot SSL bundles, `RestClient` calls to partners with private CAs, PostgreSQL `sslmode=verify-full`, Kafka SSL listeners, and expired-certificate outages.

</details>

## The idea

- **Terminate TLS** at the ingress or load balancer for public traffic; use TLS (or a mesh's mTLS) inside the cluster too for sensitive data.
- **Spring Boot SSL bundles** (3.1+) configure keystores and trust stores once and reuse them for the server, `RestClient`, data sources and Kafka, with hot reload of renewed certificates.
- **Trust only what you need:** for partner APIs with a private CA, add that CA to a dedicated trust store rather than disabling verification.
- **Verify hostnames**: certificate validation without hostname checks is useless.
- **mTLS** for high-value service-to-service or B2B links; map the client certificate's subject to an identity.
- **Monitor expiry** and automate renewal (cert-manager in Kubernetes).

## In code

```yaml
spring:
  ssl:
    bundle:
      pem:
        server:
          reload-on-update: true
          keystore:
            certificate: file:/etc/tls/tls.crt
            private-key: file:/etc/tls/tls.key
        partner:
          truststore:
            certificate: classpath:certs/partner-ca.pem
server:
  port: 8443
  ssl:
    bundle: server
```

```java
@Bean
RestClient partnerClient(RestClient.Builder b, SslBundles bundles) {
    var settings = ClientHttpRequestFactorySettings.defaults().withSslBundle(bundles.getBundle("partner"));
    return b.baseUrl("https://api.partner.example")
            .requestFactory(ClientHttpRequestFactoryBuilder.detect().build(settings))
            .build();
}
```

```text
javax.net.ssl.SSLHandshakeException: PKIX path building failed:
  unable to find valid certification path to requested target
-> the server's CA (or an intermediate) isn't in the trust store being used
```

## Pitfalls & production gotchas

- **"Trust all certificates"** code copied from Stack Overflow to fix PKIX errors, which disables protection entirely.
- **Missing intermediate certificates** on the server: browsers cope, Java clients fail.
- **Expired certificates** taking down service-to-service calls at 3 a.m.; monitor and automate.
- **TLS only at the edge** while sensitive data crosses the internal network in clear text.
- **Database connections without verification** (`sslmode=require` encrypts but doesn't verify the server; use `verify-full`).

## Interview angle

> **What does TLS provide?** Confidentiality, integrity and server authentication for a connection.
>
> **How do you fix "PKIX path building failed"?** Add the correct CA (or the missing intermediate) to the trust store the client uses; never disable verification.
>
> **What is mTLS and when would you use it?** Both sides present certificates; used for service-to-service or partner connections where the client must be strongly authenticated.

## My notes

<p class="empty">Nothing here yet.</p>
