# Full Stack Notes

Key concepts of Java full-stack development, in the same format as the [MSDS notes](https://suryarao.in/msds/).
Live at **https://suryarao.in/dev/**. GitHub Pages builds it with Jekyll.

| Track | URL | Status |
|---|---|---|
| Spring Boot & the Spring Container | [/dev/boot](https://suryarao.in/dev/boot/) | 20 concepts |
| Data Access with JPA, Hibernate & Spring Data | [/dev/jpa](https://suryarao.in/dev/jpa/) | 20 concepts |
| 14 more tracks | listed in `_data/tracks.yml` | planned |

## How it's organised

- **Tracks** live in `_data/tracks.yml` (order, title, area, about, topics, `status: live | planned`). A live track also needs `tracks/<slug>.md` (its notes and track map); planned tracks show on the home page as "Planned".
- **Concepts**: 20 per track, one file each in `_concepts/<track>/<slug>.md`, served at `/dev/<track>/<slug>/`, ordered by `n:`. Each page has a "New to this?" intro, a collapsed "Background & big picture" block, then The idea, In code, Pitfalls & production gotchas, Interview angle and My notes.
- **`layers:`** in a concept's front matter highlights where it acts in the "Where it sits" strip in the sidebar: `client filter controller service repository db container`.
- **Versions** every code sample assumes are set once in `_config.yml` (`versions:`).

## Writing a new track

Write the concepts in one plain-text file (format at the top of `_scripts/new_concepts.py`) and run

    python _scripts/new_concepts.py path/to/track.txt

It numbers the concepts, writes the front matter, expands link shorthand (`(@slug)`, `(@track/slug)`, `(msds:course/slug)`) and refuses to write anything if a link points nowhere. Then set the track's `status: live` and add `tracks/<slug>.md`.

Writing rules: no em dashes; put generics and annotations in backticks in prose (`List<Order>`); avoid `{{` and `{%` in code samples (Liquid); a line of prose with `|` in it becomes a table, so escape it as `\|`.

Theme: deep teal on slate, adapted from the MSDS site's layout.
