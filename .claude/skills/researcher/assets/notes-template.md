---
id: src-NNN
url: https://...
title: ...
author: ...
accessed: YYYY-MM-DD
type: official-docs
status: complete
transcript_url: null
---

<!--
This is the structural template for a notes file. The note-taker agent
fills it in after fetching the source. Schema and rules are in
.claude/skills/researcher/references/note-taking-rubric.md.

Every bullet ends with a citation marker:  (SRC: src-NNN §<anchor>)

Anchor formats:
  - Section heading:        §Actor isolation
  - Section number:         §4.2.1
  - Video timestamp:        §12:34
  - Page number:            §p.42
  - Paragraph number:       §¶7
  - Code line range:        §src/main.rs:120-145

Omit any section the source does not cover. Do NOT invent content.
-->

## Key concepts

> "<verbatim definition from the source>"
> (SRC: src-NNN §<anchor>)

- <concept or definition> (SRC: src-NNN §<anchor>)

## Behaviors and patterns

- <paraphrase ok, citation required> (SRC: src-NNN §<anchor>)

## Code examples

```<language>
// From src-NNN §<anchor>
<code>
```

## Caveats and pitfalls

- "<verbatim warning>"
  (SRC: src-NNN §<anchor>)

## Related claims worth verifying

- <topic mentioned but not fully covered> (SRC: src-NNN §<anchor>).
  Likely needs another source.
