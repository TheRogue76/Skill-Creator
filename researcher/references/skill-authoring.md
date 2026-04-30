# Skill authoring — translating synthesis to an output skill

The `skill-author` agent reads `synthesis.md` and produces a complete skill at `research-workspace/<slug>/output-skill/`. This document covers the translation rules and skill-anatomy specifics.

## Output layout

```
output-skill/
├── SKILL.md           (required)
├── sources.md         (required)
├── references/        (optional, for chunked deep-dives)
└── agents/            (optional, only if delegation is genuinely needed)
```

## SKILL.md

### Frontmatter

```yaml
---
name: <topic-slug>
description: <one-paragraph trigger description, see below>
---
```

`name` is the kebab-case topic slug (matches the directory name).

### The description field

This is the primary triggering mechanism. Two-sentence pattern:

> **What this skill does. When to invoke it (concrete user phrases / contexts).**

Be **specific** and **trigger-rich**. The description must lean toward over-triggering — if the user mentions the topic, this skill should fire even when they don't explicitly say "use the X skill". Examples of good description shapes:

- "Comprehensive guide to Swift concurrency: actors, async/await, Sendable, structured concurrency, and Swift 6 strict checking. Use whenever the user asks about Swift concurrency, data races, actor isolation, MainActor, async functions, Tasks, TaskGroups, or migrating to Swift 6."
- "How to use the React 19 compiler. Use whenever the user asks about React 19, the new compiler, automatic memoization, removing manual `useMemo`/`useCallback`, or the rules React docs cite for compiler eligibility."

Anti-patterns to avoid:

- ❌ "A skill about Swift concurrency." (too vague)
- ❌ "Use this skill for general Swift questions." (too broad)
- ❌ "Whenever you think it's relevant." (no triggering anchors)

### Body structure

Recommended H2 sections, in order:

1. `## When to use this skill` — concrete trigger conditions and counterexamples (when NOT to use).
2. `## Overview` — drawn from synthesis `## Overview`. 4–8 sentences with citations preserved as inline footnote references.
3. `## Key concepts` — drawn from synthesis. Verbatim definitions stay verbatim.
4. `## Patterns and best practices` — actionable guidance with code examples.
5. `## Common pitfalls` — what to watch for.
6. `## Reference material` — pointers to `references/*.md` for deep dives.
7. `## Sources` — link to `sources.md`.

### Length cap

Hard cap: **500 lines**. Soft cap: **300 lines**.

If synthesis content overflows the cap:

1. Move the longest H2 section into a `references/<section>.md` file.
2. Replace the section in SKILL.md with a 3–5 sentence summary and a pointer like:

   ```markdown
   ## Key concepts

   See [references/key-concepts.md](references/key-concepts.md) for definitions
   and full discussion. The most important concepts are:

   - Actor — a reference type that protects mutable state
   - Sendable — types safe to share across concurrency domains
   - Task — a unit of asynchronous work
   ```

3. Keep moving sections to `references/` until SKILL.md fits the cap.

## sources.md (required)

Format:

```markdown
# Sources

This skill was synthesized from the following sources, accessed on the dates
listed. Every claim in this skill traces to one of these entries.

## Official documentation

### src-1 — The Swift Programming Language: Concurrency

- URL: https://docs.swift.org/swift-book/documentation/the-swift-programming-language/concurrency/
- Author: Apple
- Accessed: 2026-04-30

### src-3 — ...

[...]

## Videos

### src-7 — Migrate your app to Swift 6 (WWDC 2024)

- URL: https://developer.apple.com/videos/play/wwdc2024/10141/
- Author: Apple — Doug Gregor & Holly Borla
- Accessed: 2026-04-30

[...]
```

Group by source class. Within each group, list ids in numeric order.

## Citation handling in the output skill

Citation markers from synthesis (`(SRC: src-3 §Actor isolation)`) are preserved in the output skill **as inline footnote references** that link into `sources.md`. Two acceptable styles:

**Inline link style** (preferred for short skills):

```markdown
Actors prevent data races by serializing access to mutable state
([src-3](sources.md#src-3-)).
```

**Footnote style** (preferred for long skills):

```markdown
Actors prevent data races by serializing access to mutable state.[^src-3]

[^src-3]: src-3 §Actor isolation. See [sources.md](sources.md#src-3-).
```

Pick one style and use it consistently. Do not mix.

## references/*.md

When SKILL.md overflows, content moves here. Conventions:

- Filename matches the section: `key-concepts.md`, `patterns.md`, `pitfalls.md`.
- Each file starts with a 1-sentence purpose statement.
- Citation markers are preserved (same style as SKILL.md).
- Files over 300 lines should have a table of contents at the top.

## agents/*.md (only when needed)

Add an agent **only if** the synthesis describes a multi-step workflow that benefits from delegation — e.g. a review process, a migration walk, a multi-tool pipeline. Do **not** add an agent speculatively.

If you add an agent, it follows the structure used by `researcher/agents/*.md`:

```markdown
---
name: <agent-name>
description: <when to use>
---

# <Title>

## Inputs
## Process
## Output format
## Hard rules
```

## What the skill-author MUST NOT do

- Add content not present in `synthesis.md`. The synthesis is the only input. If something is missing, leave a `[NEEDS-SOURCE]` marker — do not invent.
- Drop citation markers. Every claim that had a citation in synthesis keeps a citation in the skill.
- Write a description that doesn't trigger. Re-read the description rules above.
- Exceed 500 lines in SKILL.md. Move content to `references/`.

## Final checklist

Before declaring the skill done:

- [ ] `SKILL.md` has frontmatter with `name` and `description`.
- [ ] Description is trigger-rich and specific.
- [ ] Body is under 500 lines.
- [ ] Every section has citations (or a `[NEEDS-SOURCE]` marker).
- [ ] `sources.md` lists every source with URL + access date.
- [ ] Citation markers all resolve via `sources.md`.
- [ ] No `(SRC: ...)` tokens with ids that aren't in `sources-final.json` (validated by `validate_citations.py`).
