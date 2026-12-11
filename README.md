# Full Stack Notes

Key concepts of Java full-stack development, in the same format as the [MSDS notes](https://suryarao.in/msds/).
Live at **https://suryarao.in/dev/**. GitHub Pages builds it with Jekyll.

| Track | URL | Status |
|---|---|---|
| Spring Boot & the Spring Container | [/dev/boot](https://suryarao.in/dev/boot/) | 20 concepts |
| Data Access with JPA, Hibernate & Spring Data | [/dev/jpa](https://suryarao.in/dev/jpa/) | 20 concepts |
| 14 more tracks | listed in `_data/tracks.yml` | 20 concepts each |
| Claude & the Claude Platform | [/dev/claude](https://suryarao.in/dev/claude/) | 22 concepts, open-ended |
| Agentic Development | [/dev/agentic](https://suryarao.in/dev/agentic/) | 22 concepts, open-ended |

## How it's organised

- **Tracks** live in `_data/tracks.yml` (order, title, area, about, topics, `status: live | planned`). A live track also needs `tracks/<slug>.md` (its notes and track map); planned tracks show on the home page as "Planned".
- **Concepts**: 20 per track (Claude and Agentic are open-ended and grow as the field does), one file each in `_concepts/<track>/<slug>.md`, served at `/dev/<track>/<slug>/`, ordered by `n:`. Each page has a "New to this?" intro, a collapsed "Background & big picture" block, then The idea, In code, Pitfalls & production gotchas, Interview angle and My notes.
- **`layers:`** in a concept's front matter highlights where it acts in the "Where it sits" strip in the sidebar: `client filter controller service repository db container`.
- **Versions** every code sample assumes are set once in `_config.yml` (`versions:`).

## Writing a new track

Write the concepts in one plain-text file (format at the top of `_scripts/new_concepts.py`) and run

    python _scripts/new_concepts.py path/to/track.txt

It numbers the concepts, writes the front matter, expands link shorthand (`(@slug)`, `(@track/slug)`, `(msds:course/slug)`) and refuses to write anything if a link points nowhere. Then set the track's `status: live` and add `tracks/<slug>.md`.

Writing rules: no em dashes; put generics and annotations in backticks in prose (`List<Order>`); avoid `{{` and `{%` in code samples (Liquid); a line of prose with `|` in it becomes a table, so escape it as `\|`.

Theme: deep teal on slate, adapted from the MSDS site's layout.

## Flashcards, magazine and blog links

The track and concept pages link to three companions, each from a file in `_data/` written by another repo's script:

| File | Written by | Links to |
|---|---|---|
| `flashcards.json` | `python dev_sync.py ../dev` in anki-ml-ds | the Full Stack flashcards at suryarao.in/anki-ml-ds/fullstack/ |
| `magazine.json` | `python tools/dev/build_dev.py` in magazine | the STACK/TRACE issues at suryarao.in/magazine/ |
| `blog.json` | `python _scripts/build_blog_links.py` here | "The Java Full Stack" posts on blog.suryarao.in |

Rerun the first two after editing concept pages, and the third after the blog's posts change (their URLs carry the post date).
