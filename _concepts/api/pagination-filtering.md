---
layout: concept
track: api
n: 7
slug: pagination-filtering
title: "Pagination, Filtering, Sorting & Field Selection"
gist: "Let clients ask for just the slice of a collection they need, with stable cursors and a small, consistent query language."
layers: [client, controller]
permalink: /api/pagination-filtering/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Collections grow. `GET /orders` that returned 50 rows at launch returns 5 million two years later. Every list endpoint therefore needs **pagination** from day one, plus a consistent way to **filter** (only open orders), **sort** (newest first) and sometimes **select fields** (just id and total).

The two main paging styles are **offset** (`?page=3&size=20`), easy and familiar, and **cursor** (`?after=eyJpZCI6NDJ9&limit=20`), which stays fast and stable on huge or fast-changing data. Most large public APIs use cursors.

**Words you'll meet below**

- **Offset pagination**: skip N items, return M.
- **Cursor pagination**: continue after an opaque token marking the last item seen.
- **Page size limit**: the maximum items per page the server allows.
- **Filter parameter**: a query parameter restricting results, such as `status=OPEN`.
- **Sort parameter**: ordering, such as `sort=-createdAt` (minus for descending).
- **Sparse fieldsets**: returning only requested fields, such as `fields=id,total`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Pagination is where API design meets database performance: offsets cost more the deeper you go, cursors map to keyset queries on an index. Stripe, Slack, GitHub and Facebook's Graph API all moved to cursors at scale. JSON:API, OData and GraphQL each standardise their own filter languages.

**In this track.** The database side is in [pagination: offset vs keyset]({{ site.baseurl }}/jpa/pagination/); payload conventions in [payload design]({{ site.baseurl }}/api/payload-design/); caching list responses in [HTTP caching]({{ site.baseurl }}/api/http-caching/). [GraphQL]({{ site.baseurl }}/api/graphql/) solves field selection differently.

**Where it shows up.** Every list endpoint, Spring's `Pageable` binding, infinite scroll in frontends, and exports that time out because they page with offsets through millions of rows.

</details>

## The idea

- **Default and maximum page size** on every list endpoint; reject or clamp larger requests.
- **Cursor responses** include `nextCursor` (and maybe `prevCursor`); the cursor is opaque (base64 of the last sort key and id) so you can change its internals.
- **Offset responses** may include `totalCount`, but counting is expensive on big tables; make it optional.
- **Filters:** simple `field=value` and a few operators (`createdAfter`, `minTotal`); avoid inventing a full query language unless you need one.
- **Sorting:** whitelist sortable fields that are indexed; always add a unique tiebreaker internally.
- **Field selection** only if payloads are big and clients vary; otherwise design specific endpoints.

## In code

```http
GET /api/orders?status=OPEN&sort=-createdAt&limit=20&after=eyJ0IjoiMjAyNi0xMi0xMFQxNTozMDowMFoiLCJpZCI6NDJ9

200 OK
{
  "items": [ { "id": "ord_41", "total": {"amount": "12.00", "currency": "USD"}, "createdAt": "2026-12-10T15:29:10Z" } ],
  "nextCursor": "eyJ0IjoiMjAyNi0xMi0xMFQxNTowMTowMFoiLCJpZCI6MjF9",
  "hasMore": true
}
```

```java
record Cursor(Instant t, long id) {
    String encode() { return Base64.getUrlEncoder().encodeToString((t + "|" + id).getBytes(UTF_8)); }
    static Cursor decode(String s) {
        String[] p = new String(Base64.getUrlDecoder().decode(s), UTF_8).split("\\|");
        return new Cursor(Instant.parse(p[0]), Long.parseLong(p[1]));
    }
}
// repository: where (created_at, id) < (:t, :id) order by created_at desc, id desc limit :limit + 1
```

## Pitfalls & production gotchas

- **No limit** on list endpoints, eventually returning everything.
- **Sorting by unindexed fields** chosen by clients turns into full table scans; whitelist.
- **Exposing raw database values in cursors** lets clients forge them; treat cursors as untrusted input and validate.
- **Offset paging over changing data** shows duplicates or skips items as rows are inserted.
- **Filters that bypass authorisation** (`?customerId=` someone else's); always intersect with what the caller may see.

## Interview angle

> **Offset or cursor pagination?** Offset for small datasets and "jump to page"; cursor for large or changing data and infinite scroll, because it uses keyset queries and is stable.
>
> **What goes in a cursor?** An opaque encoding of the last item's sort key and unique id.
>
> **How do you stop clients sorting by expensive fields?** Whitelist sortable fields that have supporting indexes.

## My notes

<p class="empty">Nothing here yet.</p>
