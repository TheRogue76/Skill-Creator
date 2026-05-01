---
id: src-7
url: https://www.swift.org/migration/documentation/migrationguide/
title: Migrating to Swift 6
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "Swift's concurrency system, introduced in https://www.swift.org/blog/swift-5.5-released/, makes asynchronous and parallel code easier to write and understand."
> (SRC: src-7 §Overview)

> "With the Swift 6 language mode, the compiler can now guarantee that concurrent programs are free of data races."
> (SRC: src-7 §Overview)

> "There is a distinction between the *compiler version* and *language mode*. The Swift 6 compiler supports four distinct language modes: \"6\", \"5\", \"4.2\", and \"4\"."
> (SRC: src-7 §Overview)

## Behaviors and patterns

- When the Swift 6 language mode is enabled, compiler safety checks that were previously optional become required (SRC: src-7 §Overview).
- Adopting the Swift 6 language mode is entirely under your control on a per-target basis (SRC: src-7 §Overview).
- Targets that build with previous modes, as well as code in other languages exposed to Swift, can all interoperate with modules that have been migrated to the Swift 6 language mode (SRC: src-7 §Overview).
- The migration guide provides articles and code examples that explain the concepts used by Swift's data-race safety model (SRC: src-7 §Overview).
- The guide outlines a possible way to get started with migration (SRC: src-7 §Overview).
- The guide shows how to enable complete concurrency checking for Swift 5 projects (SRC: src-7 §Overview).
- The guide demonstrates how to enable the Swift 6 language mode (SRC: src-7 §Overview).
- The guide presents strategies to resolve common problems and provides techniques for incremental adoption (SRC: src-7 §Overview).
- The guide is organized into chapters covering Data Race Safety, Migration Strategy, Enabling Data Race Safety, Common Problems, Incremental Adoption, Feature Migration, Source Compatibility, and Library Evolution (SRC: src-7 §Overview).
- A separate "Swift Concurrency in Depth" section covers Runtime Behavior (SRC: src-7 §Swift Concurrency in Depth).

## Caveats and pitfalls

- "The Swift 6 language mode is *opt-in*. Existing projects will not switch to this mode without configuration changes."
  (SRC: src-7 §Overview)

## Related claims worth verifying

- The guide links to sub-articles on DataRaceSafety, MigrationStrategy, EnableDataRaceSafety, CommonProblems, IncrementalAdoption, FeatureMigration, SourceCompatibility, LibraryEvolution, and RuntimeBehavior, which contain the substantive technical content not included in this overview page (SRC: src-7 §Overview). Likely needs another source (the individual sub-articles).
- The guide is described as "under active development" and contributions are accepted via the swift-migration-guide GitHub repository (SRC: src-7 §Contributing). Likely needs another source for current state.
