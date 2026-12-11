"""Write concept pages for one track from a plain-text source file.

    python _scripts/new_concepts.py <source.txt> [<source.txt> ...] [--force]

Several files may be given; files for the same track are joined in order, and links between
the tracks being written are checked against each other.

Source format (first line names the track):

    track: boot
    @@ ioc-di
    title: Inversion of Control & Dependency Injection
    gist: One-line summary shown in the page header.
    layers: container, service        (client filter controller service repository db container)
    ::intro
    Plain-language paragraphs for "New to this? Start here."
    ::words
    - **term**: definition
    ::context
    **The bigger picture.** ...  **In this track.** ...  **Where it shows up.** ...
    ::body
    ## The idea ... ## In code ... ## Pitfalls & production gotchas ... ## Interview angle ...

Link shorthand: (@slug) is a concept in the same track, (@track/slug) one in another track,
(msds:course/slug) a page on suryarao.in/msds. Each one is checked before anything is written.
Concepts are numbered in the order they appear. Existing pages are skipped unless --force.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MSDS = os.path.join(os.path.dirname(ROOT), "msds", "_concepts")


def parse(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    track = lines[0].split(":", 1)[1].strip()
    items, cur, sec = [], None, None
    for ln in lines[1:]:
        if ln.startswith("@@ "):
            cur = {"slug": ln[3:].strip(), "meta": {}, "sec": {}}
            items.append(cur); sec = None
        elif cur is None:
            continue
        elif ln.startswith("::"):
            sec = ln[2:].strip(); cur["sec"][sec] = []
        elif sec is None and ":" in ln:
            k, v = ln.split(":", 1); cur["meta"][k.strip()] = v.strip()
        elif sec is not None:
            cur["sec"][sec].append(ln)
    return track, items


def main():
    force = "--force" in sys.argv
    tracks = {}
    for src in [a for a in sys.argv[1:] if a != "--force"]:
        tr, its = parse(src)
        tracks.setdefault(tr, []).extend(its)
    known = {(tr, it["slug"]) for tr, its in tracks.items() for it in its}
    bad = False
    for track, items in tracks.items():
        bad |= write_track(track, items, known, force)
    sys.exit(1 if bad else 0)


def write_track(track, items, known, force):
    slugs = {it["slug"] for it in items}
    errors = []

    def link(m, cur):
        target = m.group(1)
        if target.startswith("msds:"):
            t = target[5:]
            if os.path.isdir(MSDS) and not os.path.exists(os.path.join(MSDS, t + ".md")):
                errors.append(f"{cur}: no MSDS page {t}")
            return f"(https://suryarao.in/msds/{t}/)"
        t = target[1:]
        tr, sl = (t.split("/", 1) if "/" in t else (track, t))
        ok = (tr, sl) in known or os.path.exists(os.path.join(ROOT, "_concepts", tr, sl + ".md"))
        if not ok:
            errors.append(f"{cur}: bad link {target}")
        return "({{ site.baseurl }}/%s/%s/)" % (tr, sl)

    pages = []
    for n, it in enumerate(items, 1):
        s, m = it["slug"], it["meta"]
        for need in ("title", "gist", "layers"):
            if need not in m: errors.append(f"{s}: missing {need}")
        for need in ("intro", "words", "context", "body"):
            if need not in it["sec"]: errors.append(f"{s}: missing ::{need}")
        if errors: continue
        sec = {k: "\n".join(v).strip() for k, v in it["sec"].items()}
        layers = ", ".join(x.strip() for x in m["layers"].split(","))
        q = lambda x: '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'
        doc = (f"---\nlayout: concept\ntrack: {track}\nn: {n}\nslug: {s}\ntitle: {q(m['title'])}\n"
               f"gist: {q(m['gist'])}\nlayers: [{layers}]\npermalink: /{track}/{s}/\n---\n\n"
               f'<div class="intro" markdown="1">\n\n**New to this? Start here.**\n\n{sec["intro"]}\n\n'
               f"**Words you'll meet below**\n\n{sec['words']}\n\n</div>\n\n"
               f'<details class="context" markdown="1">\n<summary>Background &amp; big picture</summary>\n\n'
               f"{sec['context']}\n\n</details>\n\n{sec['body']}\n\n## My notes\n\n<p class=\"empty\">Nothing here yet.</p>\n")
        doc = re.sub(r"\((@[\w/-]+|msds:[\w/-]+)\)", lambda mm: link(mm, s), doc)
        if "—" in doc: errors.append(f"{s}: em dash")
        pages.append((s, doc))

    if errors:
        print("\n".join(errors)); return True
    os.makedirs(os.path.join(ROOT, "_concepts", track), exist_ok=True)
    for s, doc in pages:
        p = os.path.join(ROOT, "_concepts", track, s + ".md")
        if os.path.exists(p) and not force:
            print("skip", s); continue
        open(p, "w", encoding="utf-8", newline="\n").write(doc)
    print(f"ok: {len(pages)} pages for {track}")
    return False


if __name__ == "__main__":
    main()
