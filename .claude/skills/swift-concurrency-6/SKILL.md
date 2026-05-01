---
name: swift-concurrency-6
description: Comprehensive guide to Swift concurrency, the Swift 6 strict concurrency / data-race-safety language mode, and Swift 6.2 "Approachable Concurrency" features (default actor isolation, `nonisolated(nonsending)`, `@concurrent`). Use whenever the user asks about migrating from Swift 5 to Swift 6, enabling strict concurrency checking, fixing Sendable / actor-isolation / data-race compiler errors, `@MainActor`, `@preconcurrency`, `@unchecked Sendable`, async/await, Tasks, TaskGroups, structured concurrency, continuations, `swift-tools-version`, `SWIFT_APPROACHABLE_CONCURRENCY`, `-default-isolation`, Xcode 26 build settings, or Swift concurrency debugging/profiling.
---

# Swift concurrency, Swift 6, and Swift 6.2 approachable concurrency

## When to use this skill

Use this skill when the user is working on or asking about:

- Swift's concurrency model: `async`/`await`, `Task`, `TaskGroup`, `async let`, structured concurrency, cancellation, `AsyncSequence`, `AsyncStream`, continuations.
- Actors and isolation: `actor` types, `@MainActor`, global actors, `nonisolated`, `nonisolated(nonsending)`, `isolated` parameters, actor reentrancy, cross-actor references.
- `Sendable` and data-race safety: missing `Sendable` conformance errors, `@Sendable` closures, `@unchecked Sendable`, region-based isolation, `sending` parameters.
- Strict concurrency checking: enabling Minimal/Targeted/Complete checking under Swift 5, the `StrictConcurrency` upcoming feature flag, `-strict-concurrency=complete`.
- Swift 6 language mode: switching `swift-tools-version` to 6.0, setting `SWIFT_VERSION = 6`, fixing Swift 6 errors, per-target migration, `@preconcurrency` import / conformance.
- Swift 6.2 "Approachable Concurrency": the `SWIFT_APPROACHABLE_CONCURRENCY` build setting, default actor isolation (SE-0466), `-default-isolation MainActor`, `nonisolated(nonsending)` and `@concurrent` (SE-0461), `InferIsolatedConformances`, isolated conformances.
- Migration playbooks: incremental adoption, ordering modules, bridging unmigrated dependencies with `@preconcurrency`, dynamic isolation via `MainActor.assumeIsolated` and `MainActor.run`.
- Interop: bridging completion-handler APIs with `withCheckedThrowingContinuation`, Objective-C imports, `NS_SWIFT_UI_ACTOR`, `NS_SWIFT_NONISOLATED`, delegate-based APIs like `CLLocationManagerDelegate`.
- Tooling: `Package.swift` (`swiftLanguageModes`, `swiftLanguageMode`, `defaultIsolation`, upcoming-feature flags), Xcode build settings, xcconfig, LLDB `swift task info`, named tasks, the Swift Concurrency Instruments template.

Use this skill even if the user does not say "Swift 6" but is hitting concurrency compiler errors, asking about `@MainActor` annotations, or asking how `Task { ... }` interacts with actor isolation.

Do not use this skill for general Swift questions unrelated to concurrency (syntax, generics, value types, protocols-in-isolation), iOS UI work that does not involve concurrency, or non-Swift languages.

## Quick orientation

Swift's concurrency model "provides a standard set of language tools and techniques for concurrent programming", built on async functions, tasks, and actors. The Swift 6 language mode introduces compile-time data-race safety: when enabled, the compiler can guarantee concurrent programs are free of data races, by default. The Swift 6 language mode is opt-in on a per-target basis — existing projects keep their current language mode until they explicitly change it.

Swift 6.2 introduces "Approachable Concurrency", a set of changes designed to reduce boilerplate and let developers write safe concurrent code more naturally. It includes the option to isolate code to the main actor by default, the new behavior that `nonisolated async` functions run on the caller's actor (`nonisolated(nonsending)`), and the `@concurrent` attribute for opting back into background execution. Migration is intended to be incremental: enable strict concurrency checking under Swift 5, fix diagnostics, switch to Swift 6 mode, then optionally enable Swift 6.2 approachability features.

## Reference material

- [references/key-concepts.md](references/key-concepts.md) — definitions of async/await, Task, structured concurrency, cancellation, Sendable, region-based isolation, actors, isolation, `nonisolated`/`isolated`, actor reentrancy, MainActor, continuations, AsyncSequence, strict concurrency checking, `@preconcurrency`, Swift 6 language mode, Swift 6.2 approachable concurrency, default actor isolation (SE-0466), `nonisolated(nonsending)` and `@concurrent` (SE-0461), and the Approachable Concurrency build setting.
- [references/patterns.md](references/patterns.md) — recommended approaches for actor isolation, MainActor usage, structured concurrency, continuations, `@concurrent`, capture lists, bounded task groups, app architecture, and the full incremental migration playbook (Swift 5 strict checking → Swift 6 language mode → Swift 6.2 approachability features → bridging unmigrated code).
- [references/pitfalls.md](references/pitfalls.md) — common mistakes including state changes across `await`, multi-resume continuations, blocking primitives in tasks, non-isolated deinit, global mutable state under strict concurrency, closure-capture races, protocol conformance isolation mismatch, split isolation, stateless actors, cascading migration errors, unmarked Sendable closures, and disagreements about `@unchecked Sendable` and `@preconcurrency` opt-outs.
- [references/examples.md](references/examples.md) — annotated code: async functions, `async let`, TaskGroups, cancellation loops, actors, cross-actor transfers, Sendable structs/closures/conditional conformance, continuation bridges, `Package.swift` snippets (Swift 6 mode, per-target Swift 5, `defaultIsolation`, upcoming features), `nonisolated(nonsending)` / `@concurrent`, default-isolation behavior, common compiler-error fixes (global var, deinit), `@preconcurrency import`, isolated conformances, `MainActor.assumeIsolated` for delegates, and an approachable-concurrency code-along.
- [references/tooling.md](references/tooling.md) — `Package.swift` configuration (`swift-tools-version`, `swiftLanguageModes`, `swiftLanguageMode`, `SwiftSetting.defaultIsolation`), compiler flags (`-default-isolation`, `-strict-concurrency=complete`, `-disable-dynamic-actor-isolation`), Xcode build settings (`SWIFT_VERSION`, `SWIFT_STRICT_CONCURRENCY`, `SWIFT_APPROACHABLE_CONCURRENCY`, "Default Actor Isolation"), and LLDB / Instruments support for tasks.
- [references/interop.md](references/interop.md) — bridging completion handlers via `withCheckedThrowingContinuation`, Combine `singleOutput`, Objective-C imports (`NS_SWIFT_UI_ACTOR`, `NS_SWIFT_NONISOLATED`, import-as-async heuristic), runtime executor checks via `dispatch_assert_queue`, and AsyncStream as a Combine-like alternative.
