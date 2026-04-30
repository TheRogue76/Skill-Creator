# Synthesis format

`synthesis.md` is the structured knowledge artifact that combines every notes file into a coherent picture of the topic. It's also the input the `skill-author` agent reads to write the output skill.

## Location

```
research-workspace/<slug>/synthesis.md
```

## The hard rule

The synthesizer has **no knowledge outside `notes/`**. Every claim has a citation marker that points to a notes file (which itself points to a real source). Every uncovered subsection is marked `[NEEDS-SOURCE]` — never filled from training data. Read [citation-rules.md](citation-rules.md).

## Frontmatter

```yaml
---
topic: Swift Concurrency
slug: swift-concurrency-graph
generated_at: 2026-04-30
note_count: 12
gap_count: 0
---
```

`note_count` is the number of `notes/*.md` files with `status: complete`. `gap_count` is the number of unresolved entries in `gaps.md`.

## Required sections

Every synthesis includes the following H2 sections. If a section has nothing to say, write `[NEEDS-SOURCE]` under it — do not omit the heading.

### `## Overview`

A 4–8 sentence summary of the topic in plain prose. Every sentence cites a source. Use this section to orient a reader who knows nothing about the topic.

```markdown
Swift Concurrency is Apple's structured concurrency model introduced in
Swift 5.5 (SRC: src-1 §Introduction). Its core primitives are async functions,
tasks, and actors (SRC: src-1 §Core primitives) (SRC: src-3 §Actors).
[...]
```

### `## Key concepts`

One subsection per canonical concept. The first paragraph of each subsection is the **verbatim definition** from the source (in a blockquote), followed by paraphrased context.

```markdown
### Actor

> "An actor is a reference type that protects access to its mutable state."
> (SRC: src-3 §Defining actor types)

Actors serialize access to their members so concurrent calls do not race
(SRC: src-3 §Actor isolation). External callers must `await` actor-isolated
methods (SRC: src-7 §05:42).
```

Order concepts by dependency — define `Task` before `TaskGroup`, `Sendable` before `actor`, etc.

### `## Patterns and best practices`

Recommended approaches the sources endorse. Each bullet is a pattern with a one-line summary, a citation, and (when sources gave one) a code example.

```markdown
- **Move expensive work off the main actor.** Use `nonisolated` async
  functions or dispatch to a background task when the work doesn't need UI
  access (SRC: src-7 §12:01).

  ```swift
  // From src-7 §12:34
  nonisolated func parseLargePayload() async -> Result { ... }
  ```
```

### `## Common pitfalls`

Failure modes the sources warn about.

```markdown
- **`@unchecked Sendable` is unsafe.** Sources advise avoiding it unless the
  type's thread safety has been independently proven (SRC: src-3 §Sendable)
  (SRC: src-7 §15:08).
```

### `## Code examples`

A curated set of complete examples that illustrate the most important patterns. Each example is captioned with its source.

````markdown
### Actor isolating shared state

```swift
// From src-3 §Defining actor types
actor BankAccount {
    private var balance: Double = 0
    func deposit(_ amount: Double) {
        balance += amount
    }
    func withdraw(_ amount: Double) -> Bool {
        guard balance >= amount else { return false }
        balance -= amount
        return true
    }
}
```
````

### `## Disagreements between sources`

If two sources stated contradictory things, both views go here with their citations. Do not pick a winner.

```markdown
- Source src-3 states that X (SRC: src-3 §...). Source src-7 states that Y
  (SRC: src-7 §...). Both views are preserved; the user can decide which to
  trust.
```

If there are no disagreements, write "No disagreements between approved sources."

### `## Open questions and gaps`

Mirror the unresolved entries from `gaps.md`. Each entry says what's missing and what kind of source would resolve it.

```markdown
- `TaskGroup` cancellation semantics — not covered by approved sources.
  Likely sources: Swift Evolution proposal, the Swift book chapter on
  concurrency, or a WWDC talk on structured concurrency.
```

## Citation marker discipline

Every claim ends with at least one `(SRC: <id> §<anchor>)` marker. If a claim is supported by multiple sources, chain them:

```markdown
Actors prevent data races on their stored properties (SRC: src-3 §Actor
isolation) (SRC: src-7 §05:42).
```

## Length and structure

- Aim for 300–800 lines of synthesis depending on topic size.
- Use H3 (`###`) freely under H2 sections to group concepts/patterns.
- Avoid H4 unless absolutely necessary — too much nesting hurts the skill-author's job.
- Code blocks always have a language tag and a source comment.

## What the synthesizer must NOT do

- Write a "general background" section drawing on training data.
- Insert transitions or glue prose that asserts unsourced facts ("This is important because...").
- Combine two sources into a third claim that neither source directly stated. Synthesis is recombination, not invention.
- Fill `[NEEDS-SOURCE]` sections with educated guesses.

## What the synthesizer SHOULD do

- Reorganize notes into a coherent structure.
- Quote definitions verbatim.
- Combine bullets that say the same thing across multiple notes (chain the citations).
- Surface tensions between sources clearly.
- Mark gaps explicitly so the skill-author and the user both see them.

## Quality bar before handoff

Before declaring the synthesis done, the synthesizer self-checks:

1. Every H2/H3 section either has citation-bearing content or `[NEEDS-SOURCE]`.
2. Every claim-shaped sentence (containing `is/are/must/should/uses/requires`) has a citation marker, or is inside a `[NEEDS-SOURCE]` block.
3. No phrases like "generally", "typically", "as is well known" appear without an immediate citation.
4. Code examples have source comments.

Then `validate_citations.py` runs in Phase 7 as a hard gate.

## How synthesis maps to the output skill

`synthesis.md` is the **citation-bearing source of truth**. The `skill-author` agent transcribes it into `output-skill/` while stripping every citation marker — the output skill is operational content, with provenance preserved upstream in this file and in `notes/`.

Standard section → output-file mapping (the skill-author follows this):

| Synthesis section | Output file |
|---|---|
| `## Overview` | summarized into `SKILL.md` `## Quick orientation` (citations stripped) |
| `## Key concepts` | `references/key-concepts.md` |
| `## Patterns and best practices` | `references/patterns.md` |
| `## Common pitfalls` | `references/pitfalls.md` |
| `## Code examples` | `references/examples.md` |
| `## Disagreements between sources` | merged into `references/key-concepts.md` or `references/pitfalls.md` as appropriate |
| `## Open questions and gaps` | `references/open-questions.md` (only if non-empty) |

Verbatim blockquotes survive transcription (they're content, not citations). `(SRC: ...)` markers, `// From src-N` source comments inside code blocks, and inline links to `sources.md` are all stripped from the output. `[NEEDS-SOURCE]` markers stay.
