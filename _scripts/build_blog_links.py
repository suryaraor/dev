"""Write _data/blog.json: links from the Full Stack Notes site to the track posts on blog.suryarao.in.

Reads the published blog: every post under the full-stack topic, then, for each post,
the dev concept links inside it. A post belongs to the track whose concepts it links
most. A concept's blog link points at the first story section (h2/h3) that links to it,
and its "kid words" line comes from the post's "The 20 ideas at a glance" table.

Run from the repo root after publishing or editing a track post:
    python _scripts/build_blog_links.py
"""
import html
import json
import re
import urllib.request
from collections import Counter
from pathlib import Path

BLOG = "https://blog.suryarao.in"
TAG = "full-stack"
GLANCE = "at-a-glance"
OUT = Path(__file__).resolve().parent.parent / "_data" / "blog.json"
CONCEPT_LINK = re.compile(r'href="https://suryarao\.in/dev/([a-z0-9-]+)/([a-z0-9-]+)/"')


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "dev-blog-links"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def tag_posts():
    page = get(f"{BLOG}/tags/")
    start = page.find(f'id="{TAG}"')
    if start < 0:
        raise SystemExit(f"tag {TAG!r} not found on {BLOG}/tags/")
    nxt = re.search(r'<h[1-6][^>]+id="', page[start + 10:])
    section = page[start: start + 10 + nxt.start()] if nxt else page[start:]
    seen = []
    for href in re.findall(r'href="(/\d{4}/\d{2}/\d{2}/[^"]+/)"', section):
        if href not in seen:
            seen.append(href)
    return seen


def parse_post(path):
    page = get(BLOG + path)
    title = text(re.search(r'<h1 class="post-title">(.*?)</h1>', page, re.S).group(1))
    part = re.match(r".*?, Part (\d+):", title)
    links = CONCEPT_LINK.findall(page)
    if not links:
        return None
    course = Counter(c for c, _ in links).most_common(1)[0][0]

    # first story section that links each concept, and the "at a glance" summary
    sections, kid = {}, {}
    current_id = current_label = None
    token = re.compile(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>|<tr>(.*?)</tr>|' + CONCEPT_LINK.pattern, re.S)
    for m in token.finditer(page):
        if m.group(2):
            current_id, current_label = m.group(2), text(m.group(3))
        elif m.group(4) is not None:
            if current_id and GLANCE in current_id:
                row = CONCEPT_LINK.search(m.group(4))
                cells = re.findall(r"<td>(.*?)</td>", m.group(4), re.S)
                if row and row.group(1) == course and len(cells) >= 3:
                    kid[row.group(2)] = text(cells[-1])
        elif m.group(5) == course and current_id and GLANCE not in current_id:
            sections.setdefault(m.group(6), (current_id, current_label))
    return {
        "course": course,
        "title": title,
        "url": BLOG + path,
        "date": path.strip("/").split("/")[:3],
        "glance": next((BLOG + path + "#" + i for i in re.findall(r'id="([^"]*' + GLANCE + ')"', page)), None),
        "sections": sections,
        "kid": kid,
        "series_part": int(part.group(1)) if part else None,
    }


def main():
    courses, concepts = {}, {}
    for path in tag_posts():
        post = parse_post(path)
        if not post:
            continue
        c = post["course"]
        entry = {"title": post["title"], "url": post["url"], "date": "-".join(post["date"]), "glance": post["glance"]}
        if c not in courses or (post.get("series_part") and post["series_part"] < courses[c].get("_part", 10**6)):
            courses[c] = dict(entry, _part=post.get("series_part") or 10**6)   # a series' track link is its Part 1
        elif not post.get("series_part"):
            continue                                                            # one post per track: the first one listed
        for slug in sorted(set(post["sections"]) | set(post["kid"])):
            if f"{c}/{slug}" in concepts:
                continue
            sec = post["sections"].get(slug)
            entry = {"url": post["url"] + "#" + sec[0] if sec else post["glance"] or post["url"],
                     "label": sec[1] if sec else "The ideas at a glance"}
            if slug in post["kid"]:
                entry["kid"] = post["kid"][slug]
            concepts[f"{c}/{slug}"] = entry
        print(f"{c:5} {len(post['sections']):3} sections  {len(post['kid']):3} glance rows  {post['title']}")
    for v in courses.values():
        v.pop("_part", None)
    data = {"tag_url": f"{BLOG}/tags/#{TAG}", "courses": dict(sorted(courses.items())),
            "concepts": dict(sorted(concepts.items()))}
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(courses)} courses, {len(concepts)} concepts -> {OUT}")


if __name__ == "__main__":
    main()
