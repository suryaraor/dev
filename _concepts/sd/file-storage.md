---
layout: concept
track: sd
n: 13
slug: file-storage
title: "Files, Uploads & Object Storage"
gist: "Store files in object storage, upload and download directly with presigned URLs, keep metadata in the database, and serve through a CDN."
layers: [client, service, container]
permalink: /sd/file-storage/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Product images, invoices, user uploads and exports don't belong in your database or on your application servers' disks. **Object storage** (Amazon S3 and compatible services like Google Cloud Storage, Azure Blob, MinIO, Cloudflare R2) stores them cheaply and durably, at any scale, addressed by keys.

The scalable pattern keeps large bytes off your application: the client asks your API for permission, gets a **presigned URL**, and uploads directly to storage; downloads work the same way or go through a CDN. Your database stores **metadata** (owner, key, size, type, status). Processing (virus scanning, thumbnails, text extraction) happens asynchronously when an upload completes.

**Words you'll meet below**

- **Object storage**: flat key-value storage for files (objects) in buckets.
- **Presigned URL**: a time-limited URL granting one operation on one object.
- **Multipart upload**: uploading large files in parallel parts.
- **Storage classes / lifecycle rules**: cheaper tiers and automatic transitions or deletion.
- **Object metadata**: content type and custom attributes stored with an object.
- **Event notifications**: storage emitting events when objects are created.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** S3 (2006) defined the model, and its API is a de facto standard. Durability of eleven nines and virtually unlimited capacity made object storage the backbone for files, backups, data lakes and static websites.

**In this track.** File delivery uses [CDNs]({{ site.baseurl }}/sd/cdn-edge/); processing runs through [queues]({{ site.baseurl }}/sd/async-queues/); keys may use [generated ids]({{ site.baseurl }}/sd/id-generation/). Upload endpoints are covered in the API track ([file transfer]({{ site.baseurl }}/api/file-transfer/)); infrastructure in [infrastructure as code]({{ site.baseurl }}/ops/infrastructure-as-code/).

**Where it shows up.** Profile pictures, product images, document uploads, generated reports, backups, and storage bills.

</details>

## The idea

- **Never store large files in the database** or on local disks of stateless instances.
- **Direct uploads** with presigned PUT URLs (or POST policies with size and type limits); multipart for big files.
- **Metadata row first** (status PENDING), then confirm on upload completion (event or client callback), then process.
- **Private buckets by default**; serve downloads via presigned GET URLs or a CDN with signed URLs/cookies.
- **Validate content**: size limits, content type sniffing, virus scanning before marking files available.
- **Key design**: tenant and id prefixes, no user-supplied filenames as keys.
- **Lifecycle rules** for temporary and old files.

## In code

```java
@RestController
class UploadController {
    private final S3Presigner presigner;
    private final DocumentRepository documents;

    @PostMapping("/api/documents/uploads")
    UploadTicket start(@RequestBody @Valid NewUpload req, @AuthenticationPrincipal Jwt user) {
        if (req.sizeBytes() > 20_000_000) throw new PayloadTooLargeException();
        String key = "tenants/%s/docs/%s".formatted(user.getClaimAsString("tenant"), UUID.randomUUID());
        documents.save(Document.pending(key, user.getSubject(), req.fileName(), req.contentType(), req.sizeBytes()));

        PresignedPutObjectRequest put = presigner.presignPutObject(p -> p
            .signatureDuration(Duration.ofMinutes(10))
            .putObjectRequest(o -> o.bucket("acme-docs").key(key).contentType(req.contentType())));
        return new UploadTicket(key, put.url().toString());
    }
}

// S3 event -> queue -> worker: scan, extract, mark AVAILABLE
@SqsListener("document-uploaded")
void onUploaded(S3EventNotification event) { scanner.scanAndPublish(event.key()); }
```

## Pitfalls & production gotchas

- **Proxying large uploads through the app**, tying up threads and memory.
- **Public buckets** exposing private documents.
- **Trusting client-declared content types** and filenames.
- **No cleanup** of abandoned pending uploads.
- **Serving user uploads from your main domain**, enabling stored XSS via HTML or SVG files.

## Interview angle

> **How would you design file uploads at scale?** Clients upload directly to object storage via presigned URLs; the database stores metadata; processing runs asynchronously on upload events.
>
> **What is a presigned URL?** A time-limited URL signed with your credentials that allows a specific operation on a specific object without exposing credentials.
>
> **How do you serve private files efficiently?** Short-lived presigned GET URLs or a CDN with signed URLs, from a separate domain.

## My notes

<p class="empty">Nothing here yet.</p>
