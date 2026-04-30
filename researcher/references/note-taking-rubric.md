# Note-taking rubric

A `note-taker` agent reads one source and writes one notes file at `notes/<source-id>.md`. This document is the schema and the discipline.

## File location

```
research-workspace/<slug>/notes/<source-id>.md
```

One file per source. Filename is the source id (e.g. `src-7.md`). Never overwrite an existing notes file unless the orchestrator passes a `--rewrite` flag (e.g. after a manual paste).

## Frontmatter (required)

```yaml
---
id: src-7
url: https://developer.apple.com/videos/play/wwdc2024/10141/
title: Migrate your app to Swift 6
author: Apple — Doug Gregor & Holly Borla
accessed: 2026-04-30
type: video
status: complete
transcript_url: https://developer.apple.com/videos/play/wwdc2024/10141/?time=0
---
```

| Field | Required | Notes |
|---|---|---|
| `id` | yes | Matches `sources-final.json`. |
| `url` | yes | Canonical URL fetched. |
| `title` | yes | From the page or `<title>` tag. |
| `author` | yes | Use `null` if not visible. |
| `accessed` | yes | `YYYY-MM-DD` in the user's local date — pass `date +%F` from the orchestrator. |
| `type` | yes | One of `official-docs`, `video`, `article`, `book`, `paper`, `repo`. |
| `status` | yes | `complete` after a successful read; `needs-paste` if WebFetch failed or content is gated. |
| `transcript_url` | optional | For videos when transcripts are at a different URL. |

## Body sections

Use the following H2 sections. Omit a section entirely if the source has nothing for it — never invent content to fill a section.

### `## Key concepts`

Definitions and canonical terminology. Capture **verbatim** when the source provides a definition. Use blockquote syntax:

```markdown
> "An actor is a reference type that protects access to its mutable state."
> (SRC: src-7 §03:14)
```

For each concept the source defines, add one bullet or one quote with a citation marker.

### `## Behaviors and patterns`

Paraphrase-allowed. Behavioral facts about the topic — how things work, what they require, edge cases.

```markdown
- Calls to actor-isolated methods from outside the actor must be `await`ed
  (SRC: src-7 §05:42).
- The `@MainActor` annotation places a type or member on the main actor
  (SRC: src-7 §08:01).
```

Every bullet ends with a citation marker.

### `## Code examples`

Verbatim or near-verbatim code blocks from the source. Include the surrounding context as a comment.

````markdown
```swift
// From src-7 §10:23
actor Counter {
    private var count = 0
    func increment() { count += 1 }
}
```
````

### `## Caveats and pitfalls`

Things the source explicitly warns about.

```markdown
- "Marking a class `@unchecked Sendable` is unsafe and should be avoided"
  (SRC: src-7 §15:08).
```

### `## Related claims worth verifying`

When the source mentions something tangential the user might care about but doesn't fully cover. This signals to the synthesizer that the topic exists but needs another source.

```markdown
- Source mentions `@concurrent` in passing but does not define it
  (SRC: src-7 §20:11). Likely needs another source.
```

## Citation marker format

```
(SRC: <source-id> §<anchor>)
```

`<anchor>` is whatever lets a reader locate the claim in the source:

- Heading name for docs: `§Actor isolation`
- Section number for specs: `§4.2.1`
- Timestamp for videos: `§12:34`
- Page number for PDFs: `§p.42`
- Line range for code on github: `§lines 120-145`
- Paragraph number for articles without headings: `§¶7`

Pick whichever is most precise and stable for the source type.

## When the page is gated, paywalled, or empty

Write the file with this body:

```markdown
---
id: src-7
url: ...
title: ...
author: null
accessed: 2026-04-30
type: ...
status: needs-paste
---

## Pasted content

<!-- The user will paste the source content here. After they do, re-run note-taking on this file. -->
```

Then stop. The orchestrator will surface the file to the user.

## When the page is partially accessible

If `WebFetch` returns the page but key sections are clearly missing (e.g. "Subscribe to read more"), capture what you can in the body sections and add a footer:

```markdown
## Access note

Page returned content for sections X and Y, but section Z requires subscription
and is not in the notes (SRC: src-7 §Access).
```

Set `status: complete` only if you got something usable; otherwise `status: needs-paste`.

## Anti-paraphrasing checklist

For each section, ask:

- Did I quote canonical definitions verbatim? (required)
- Did I add a citation to every bullet? (required)
- Did I omit a fact because the source didn't say it, or did I fill it from training data? (omit only)
- Did I leave a section out because the source didn't cover it, or did I write filler? (leave out only)

## Length

Notes files have no fixed length. A dense WWDC talk might produce 200 lines of notes; a short blog post, 30. Capture every concept and behavior the source covers; do not pad.

## Common mistakes to avoid

1. **Citation drift.** Adding a marker that points to the wrong section. Verify the anchor as you write.
2. **Smuggled inferences.** "The author implies X." If the source didn't state X, don't write it. Inference is the synthesizer's job, not the note-taker's.
3. **Reordering for clarity.** Keep notes structurally close to the source's order. The synthesizer will re-organize later.
4. **Over-paraphrasing.** When in doubt, quote.
