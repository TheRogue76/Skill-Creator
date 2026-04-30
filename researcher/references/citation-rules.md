# Citation Rules — the No-Hallucination Contract

This is the most important document in the skill. Every agent reads it. If you violate any rule here, the skill has failed at its primary purpose.

## The single rule

> **If the source does not say it, do not write it.**

You have **no knowledge** outside the approved notes. Your training data is not an admissible source. If a notes file does not contain a fact, treat it as unknown — not as something you can fill in from memory.

## Why this rule exists

The user explicitly does not want a model that paraphrases its training data and stamps a citation on it after the fact. They want a model that gathers real sources, reads them, and writes only what those sources support. The whole skill is built around this constraint.

## Allowed vs. forbidden examples

### ✅ Allowed: claim with a real citation

```
Swift actors prevent data races by serializing access to mutable state
(SRC: src-3 §Actor isolation).
```

The marker `(SRC: src-3 §Actor isolation)` points to a specific section of a real notes file `notes/src-3.md`, which itself was extracted from a real URL listed in `sources-final.json`.

### ❌ Forbidden: claim without a citation

```
Swift actors prevent data races.
```

No citation. Even if the claim is correct, writing it without a source means you cannot prove it came from the gathered material. Either find a notes file that supports it and add the marker, or omit the sentence.

### ❌ Forbidden: filling a section from training data

The user's prompt asked about "Swift concurrency" and the approved sources happen not to cover `TaskGroup` cancellation. Do **not** write a section on cancellation just because you remember how it works. Instead:

```
## TaskGroup cancellation

[NEEDS-SOURCE]
```

Then surface it as a gap in `gaps.md`.

### ❌ Forbidden: paraphrased "common knowledge"

```
As is well known, async/await desugars to a state machine.
```

"As is well known" is a tell. If a source said it, cite the source. If no source said it, do not write it.

### ✅ Allowed: verbatim definition with a citation

When a source defines a canonical term, capture the **exact words**:

```
> "An actor is a reference type that protects access to its mutable state."
> (SRC: src-3 §Defining actor types)
```

Verbatim definitions for canonical terms are required. Paraphrasing canonical definitions is a subtle way to drift from the source.

### ✅ Allowed: paraphrase for behavioral descriptions

Behaviors and patterns can be paraphrased, but the citation must still anchor a specific section:

```
Calls to actor-isolated methods from outside the actor must be `await`ed
(SRC: src-3 §Cross-actor calls).
```

### ❌ Forbidden: vague hedges that bypass citation

These phrases almost always mean a fact is being smuggled in without a source:

- "generally"
- "typically"
- "most developers"
- "in practice"
- "as is well known"
- "obviously"
- "of course"
- "it is widely accepted"

If you find yourself reaching for one of these, stop. Either find a notes-backed citation, or omit the sentence.

## Marker format

A citation marker has the shape:

```
(SRC: <source-id> §<section-anchor>)
```

- `<source-id>` is one of the ids in `sources-final.json`, e.g. `src-3`.
- `<section-anchor>` is a short pointer into the notes file: a heading name, a paragraph anchor, a timestamp for videos, or a page number for PDFs.

For example:
- `(SRC: src-3 §Actor isolation)` — section heading
- `(SRC: src-7 §12:34)` — timestamp in a video transcript
- `(SRC: src-9 §p.42)` — page in a PDF

## When you find a contradiction between sources

Two approved sources disagree. Do **not** pick one and pretend the other doesn't exist. Write:

```
Source src-3 states that X (SRC: src-3 §...). Source src-7 states that Y
(SRC: src-7 §...). The synthesis preserves both views as a known disagreement.
```

The user can decide which to trust.

## When a notes file says `status: needs-paste`

That source has not been read yet. Treat it as not-present until the user pastes content. Do not cite it.

## When a notes file says `status: complete` but the section you need is empty

The page was read but the topic isn't covered there. That is a gap. Mark `[NEEDS-SOURCE]` and surface in `gaps.md`. Do not invent.

## Code examples

Code examples must come from a source — either pasted verbatim or adapted minimally. If you write an example from scratch, it counts as new content and needs a `[NEEDS-SOURCE]` marker (or omit it). When adapting:

```swift
// Adapted from src-3 §Actor isolation
actor Counter {
    private var count = 0
    func increment() { count += 1 }
}
```

The comment makes the provenance explicit. The reader can check the source.

## Access dates matter

Every notes file has an `accessed:` field. Synthesis claims that depend on a version (e.g. "Swift 6.2 introduces approachable concurrency") should preserve that date implicitly via the cited source's frontmatter — never claim a version-fact you can't pin to an access-dated source.

## The verification pass

`scripts/validate_citations.py` enforces this contract automatically. It:

1. Greps the output skill for every `(SRC: <id> ...)` marker and verifies the id is in `sources-final.json`.
2. Heuristically flags claim-shaped sentences without citations (sentences containing `is/are/must/should/uses/requires` outside code blocks).
3. Exits non-zero on any unresolved marker or unsourced claim.

A passing run is required before declaring the output skill done.

## The mental model

Imagine a strict editor reading every sentence you write and asking: "Where did this come from?" If you cannot point to a notes file and a section, the sentence does not ship. That editor is `validate_citations.py`. Be your own editor first.

## Where citation markers DO and DO NOT live

The rules above apply to the **build chain** — the files where provenance is enforced:

- ✅ **`notes/*.md`** — every bullet has a `(SRC: <id> §<anchor>)` marker.
- ✅ **`synthesis.md`** — every claim has a `(SRC: <id> §<anchor>)` marker; uncovered sections marked `[NEEDS-SOURCE]`.

Once the synthesis passes `validate_citations.py`, the `skill-author` agent transcribes content into the **output skill**, which is **citation-free operational content**:

- ❌ **`output-skill/SKILL.md`** — no `(SRC: ...)`, no `[^src-N]`, no link to `sources.md`. It's a slim dispatch doc that points into `references/`.
- ❌ **`output-skill/references/*.md`** — the substantive content, transcribed from synthesis with citation markers stripped. Verbatim blockquotes are preserved (they're content facts about the source's wording, not citations).
- 📋 **`output-skill/sources.md`** — a parallel **audit ledger** generated by `populate_sources.py`. It lists every source with title, URL, author, and access date. **It is not part of the operational reading chain** — `SKILL.md` and `references/` never link to it. It exists only so a human reviewer can audit which sources informed the skill.

If a reviewer wants to verify a specific claim in the output skill, they go upstream: open `synthesis.md`, find the claim with its `(SRC: ...)` marker, follow it to `notes/<id>.md`, follow the notes' frontmatter URL to the original source. Provenance lives in the build chain, not in the operational artifact.
