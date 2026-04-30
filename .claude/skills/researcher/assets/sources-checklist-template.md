# Sources for approval

Tick `[x]` to keep a source. Leave `[ ]` to drop. Add new URLs at the bottom under `## Manual additions` (one per line, optionally with ` — <title>` after the URL).

When you're done, reply **continue** in the chat. The researcher will run `parse_approval.py` to produce `sources-final.json`.

---

## Official documentation

<!-- The orchestrator fills this section after Phase 1 with one bullet per
candidate from the official-docs source-gatherer. Format per bullet:

- [ ] **src-NNN** — <title>
  - URL: <url>
  - Author: <author or n/a>
  - Published: <date or n/a>
  - Why: <1-line excerpt>
  - Auth required: <yes/no>

-->

## Videos / talks

<!-- Filled from Phase 1 video-class gatherer. Same per-bullet format.
Include transcript URL when separate from the video page. -->

## Articles / blog posts

<!-- Filled from Phase 1 article-class gatherer. Same per-bullet format. -->

## Books / papers / repos

<!-- Filled from Phase 1 book-paper-repo gatherer. Same per-bullet format. -->

---

## Manual additions

<!-- Add URLs here that the gatherers missed. One per line. Examples:

- https://example.com/great-article — A great article on the topic
- https://github.com/some/repo/blob/main/README.md
- https://example.com/paywalled-pdf  (paywalled — paste content into the
  notes file when it's created)

The parser harvests every URL it finds in this section and assigns fresh
ids continuing from the highest existing id in sources.json. -->

## Gap fills

<!-- After Phase 4 gap detection, the researcher may ask you to add URLs
that cover specific subtopics. Add them here. Same format as Manual
additions. -->
