---
id: src-35
url: https://www.donnywals.com/setting-default-actor-isolation-in-xcode-26/
title: Setting default actor isolation in Xcode 26
author: Donny Wals
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

- With Swift 6.2, Apple has made several improvements to Swift Concurrency and its approachability (SRC: src-35 §Intro).
- One of the biggest changes is that new Xcode projects will, by default, apply an implicit main actor annotation to all your code, essentially making your apps single-threaded by default (SRC: src-35 §Intro).
- `nonisolated(nonsending)` is a Swift 6.2 feature that makes nonisolated sync functions automatically inherit the calling actor's isolation instead of always running on the global executor without being isolated to any actor (SRC: src-35 §Enabling nonisolated(nonsending)).
- To get the old (pre-6.2) nonisolated behavior back, you can annotate functions with `@concurrent` (SRC: src-35 §Enabling nonisolated(nonsending)).

## Behaviors and patterns

- The build setting that controls default isolation is named "Default Actor Isolation"; you can find it in Xcode's build settings (use the search feature to locate it) (SRC: src-35 §Setting your default actor isolation).
- New Xcode 26 projects have "Default Actor Isolation" set to `MainActor` by default (SRC: src-35 §Setting your default actor isolation).
- Existing projects have "Default Actor Isolation" set to `nonisolated` (the prior behavior) (SRC: src-35 §Setting your default actor isolation).
- The author recommends setting "Default Actor Isolation" to `MainActor` for existing projects, noting you will need to refactor some code and apply explicit `nonisolated` declarations where you intended concurrency, so allocate time for the migration (SRC: src-35 §Setting your default actor isolation).
- `MainActor` and `nonisolated` are the only two valid values for the "Default Actor Isolation" setting (SRC: src-35 §Setting your default actor isolation).
- `nonisolated(nonsending)` can be enabled in one of two ways: enable the feature flag for it, or turn on "Approachable Concurrency" (SRC: src-35 §Enabling nonisolated(nonsending)).
- Turning on "Approachable Concurrency" gives you `nonisolated(nonsending)` along with other changes intended to make the compiler smarter and more sensible about how concurrent your code really is (SRC: src-35 §Enabling nonisolated(nonsending)).
- The author recommends choosing "Approachable Concurrency" if you are unsure which option to use (SRC: src-35 §Enabling nonisolated(nonsending)).

## Caveats and pitfalls

- The author notes that without the new default-isolation change "it was far too easy to accidentally introduce loads of concurrency in your apps" (SRC: src-35 §Intro).
- Switching an existing project's "Default Actor Isolation" to `MainActor` will require refactoring and adding explicit `nonisolated` declarations wherever concurrency was intended (SRC: src-35 §Setting your default actor isolation).

## Related claims worth verifying

- Article references a separate post on Swift 6.2's changes for more on `nonisolated(nonsending)` and `@concurrent` but does not fully define them here (SRC: src-35 §Enabling nonisolated(nonsending)). Likely needs another source.
- "Approachable Concurrency" is described as bundling `nonisolated(nonsending)` plus other compiler improvements, but the other changes are not enumerated in this article (SRC: src-35 §Enabling nonisolated(nonsending)). Likely needs another source.
