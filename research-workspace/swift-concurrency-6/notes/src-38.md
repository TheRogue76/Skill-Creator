---
id: src-38
url: https://www.avanderlee.com/concurrency/swift-6-migrating-xcode-projects-packages/
title: "Swift 6: What's New and How to Migrate"
author: Antoine van der Lee
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "Swift 6's goal has always been to eliminate all data races."
> (SRC: src-38 §Eliminating all data races)

> "The strict concurrency checking build setting controls the level of Sendable enforcement and actor-isolation checking performed by the Swift compiler."
> (SRC: src-38 §Enabling Strict Concurrency Checking)

- Swift 6 was announced at WWDC 2024 as a major release of Apple's programming language and first available in Xcode 16 (SRC: src-38 §Swift 6: What's New and How to Migrate).
- Swift 6 was released on June 11, 2024 during WWDC 2024 and became officially available with Xcode 16 (SRC: src-38 §FAQ).
- Strict concurrency checking has three levels: Minimal, Targeted, and Complete (SRC: src-38 §Enabling Strict Concurrency Checking).
- "Minimal: Enforce Sendable constraints only where they have been explicitly adopted and perform actor-isolation checking wherever code has adopted concurrency." (SRC: src-38 §Enabling Strict Concurrency Checking)
- "Targeted: Enforce Sendable constraints and perform actor-isolation checking wherever code has adopted concurrency, including code that has explicitly adopted Sendable." (SRC: src-38 §Enabling Strict Concurrency Checking)
- "Complete: Enforce Sendable constraints and actor-isolation checking throughout the entire project or module." (SRC: src-38 §Enabling Strict Concurrency Checking)

## Behaviors and patterns

- Swift 6's three goals are: eliminating all data races, strict concurrency checking, and more deterministic execution (SRC: src-38 §The goals of Swift 6).
- Race conditions and data races are not the same thing (SRC: src-38 §Eliminating all data races).
- After migrating to Swift 6, some hard-to-reproduce crashes related to data races may simply disappear (SRC: src-38 §Eliminating all data races).
- Data-race safety checks were previously available as warnings via the `-strict-concurrency=complete` compiler flag; in Swift 6 they result in compiler errors when diagnosing potential data races (SRC: src-38 §Enhanced concurrency support).
- Swift 6 introduces a new Synchronization library offering low-level concurrency APIs, including atomic operations and a new mutex API (SRC: src-38 §Enhanced concurrency support).
- Typed throws let you specify the error type to reduce the number of error cases callers must prepare for (SRC: src-38 §Typed throws).
- Swift 6 allows access-level modifiers (`internal`, `private`, `package`) on import declarations to manage dependency creep (SRC: src-38 §Manage dependency creep with access-level modifiers on import declarations).
- Access-level modifiers on imports help indirect clients skip loading transitive dependencies, reducing the number of dependencies to check at compile time (SRC: src-38 §Manage dependency creep with access-level modifiers on import declarations).
- Swift 6 adds `count(where:)` as a built-in functional method on sequences (SRC: src-38 §Many more improvements).
- For checking if any element matches a predicate, prefer `contains(where:)` over `count(where:)` for performance (SRC: src-38 §Many more improvements).
- Recommended migration approach is incremental adoption to keep pull requests small enough for review (SRC: src-38 §Incrementally migrating your Xcode Projects and packages to Swift 6).
- Migration steps for both Xcode projects and Swift Packages: (1) determine isolated part, (2) enable upcoming Swift 6 features one by one, (3) increase strict concurrency checking from minimal to targeted to complete, (4) change language mode to Swift 6 (SRC: src-38 §Incrementally migrating your Xcode Projects and packages to Swift 6).
- For Swift Packages, build settings are applied inside `Package.swift` rather than in Xcode build settings (SRC: src-38 §Incrementally migrating your Xcode Projects and packages to Swift 6).
- It is fine to have warnings in your project during the migration (SRC: src-38 §Incrementally migrating your Xcode Projects and packages to Swift 6).
- An app extension with fewer code files is a good first migration target to familiarize yourself with the process (SRC: src-38 §Determining an isolated part of your project).
- In Xcode, find upcoming features by searching build settings for "Upcoming features"; focus on settings containing the `$(SWIFT_UPCOMING_FEATURE_6_0)` variable since these relate directly to Swift 6 (SRC: src-38 §Enable upcoming Swift 6 language features).
- Upcoming features tied to Swift 6 will be enabled automatically when the project's language version is changed to Swift 6 (SRC: src-38 §Enable upcoming Swift 6 language features).
- The key to use for an upcoming feature inside Swift packages can be found in Xcode's Quick Help after selecting the build setting (SRC: src-38 §Enable upcoming Swift 6 language features).
- After enabling an upcoming feature and fixing warnings, open a PR with just those changes before moving to the next feature (SRC: src-38 §Enable upcoming Swift 6 language features).
- Networking layers can be a good starting point for strict concurrency adoption since they enable async/await further up the stack (SRC: src-38 §Enabling Strict Concurrency Checking).
- The team-level recommendation is to enable strict concurrency checking by default to migrate the codebase gracefully (SRC: src-38 §Enabling Strict Concurrency Checking).
- For Swift packages, set `swift-tools-version` to 6.0 in `Package.swift` to enable Swift 6 language mode for all targets (SRC: src-38 §Change the Swift Language Version to Swift 6).
- Individual targets can stay on an older Swift version using `.swiftLanguageMode(.v5)` in `swiftSettings` (SRC: src-38 §Change the Swift Language Version to Swift 6).
- After updating the language version, prior `swiftSettings` for upcoming features or strict concurrency can be removed because they are enabled by default (SRC: src-38 §Change the Swift Language Version to Swift 6).
- Projects, packages, and dependencies can each migrate to Swift 6 independently (SRC: src-38 §FAQ).
- A project does not need to wait for its dependencies to migrate before adopting Swift 6 (SRC: src-38 §FAQ).
- A dependency migrating to Swift 6 does not affect a non-migrated downstream project (SRC: src-38 §FAQ).
- Swift 6 is not solely about replacing closures with async/await; using the concurrency framework lets the compiler validate code for thread safety, with strictness warnings indicating which types must become Sendable (SRC: src-38 §FAQ).
- Swift 6 will eventually require `any` in front of existentials to indicate the performance impact (SRC: src-38 §FAQ).

## Code examples

```swift
// From src-38 §Typed throws
/// Using throws(ValidationError) we specify the error type to always be `ValidationError`
static func validate(name: String) throws(ValidationError) {
    guard !name.isEmpty else {
        throw ValidationError.emptyName
    }
    guard name.count > 2 else {
        throw ValidationError.nameTooShort(nameLength: name.count)
    }
}
```

```swift
// From src-38 §Manage dependency creep with access-level modifiers on import declarations
internal import FrameworkDependency
private import FrameworkDependencyOnlyForThisFile
package import FrameworkDependencyOnlyForFilesInThisPackage
```

```swift
// From src-38 §Many more improvements
[1, 2, 3, -1, -2].count(where: { $0 > 0 }) // → 3
```

```swift
// From src-38 §Many more improvements
[1, 2, 3, -1, -2].contains(where: { $0 > 0 }) // → true
```

```swift
// From src-38 §Enable upcoming Swift 6 language features — enabling an upcoming feature in a Swift package target
.target(
    name: "WindowMonitoring",
    dependencies: [],
    swiftSettings: [
        .enableUpcomingFeature("SWIFT_UPCOMING_FEATURE_FORWARD_TRAILING_CLOSURES")
    ]
)
```

```swift
// From src-38 §Enabling Strict Concurrency Checking — strict concurrency in a Swift package target
.target(
    name: "CoreExtensions",
    dependencies: ["Logging"],
    path: "CoreExtensions/Sources",
    swiftSettings: [
        /// Used to be like this in Xcode 14:
        SwiftSetting.unsafeFlags(["-Xfrontend", "-strict-concurrency=complete"]),

        /// Xcode 15 & 16. Remove `=targeted` to use the default `complete`. Potentially isolate to a platform to further reduce scope.
        .enableExperimentalFeature("StrictConcurrency=targeted", .when(platforms: [.macOS]))
    ]
)
```

```swift
// From src-38 §Change the Swift Language Version to Swift 6 — enabling Swift 6 language mode in Package.swift
// swift-tools-version:6.0
// The swift-tools-version declares the minimum version of Swift required to build this package.

import PackageDescription
```

```swift
// From src-38 §Change the Swift Language Version to Swift 6 — keeping a specific target on Swift 5
.target(
    name: "WindowMonitoring",
    dependencies: [],
    swiftSettings: [
        .swiftLanguageMode(.v5) // Still requires Swift 5
    ]
)
```

## Caveats and pitfalls

- "Take your time", "Don't panic", and "It's fine to have warnings in your project during the migration" are explicit guidance for handling the ride of larger migrations (SRC: src-38 §Incrementally migrating your Xcode Projects and packages to Swift 6).
- "Each step results in stricter checking and potentially more warnings. Don't go too fast here, and adopt each level individually." (SRC: src-38 §Enabling Strict Concurrency Checking)
- Some warnings introduced by upcoming features will become errors after switching language version, so fix as many as possible before changing the language mode (SRC: src-38 §Enable upcoming Swift 6 language features).
- After enabling Swift 6 language version, you may still encounter new warnings and errors despite the incremental preparation (SRC: src-38 §Change the Swift Language Version to Swift 6).
- Do not use `count(where:)` to check whether an array contains an element — `contains(where:)` is more performant (SRC: src-38 §Many more improvements).

## Related claims worth verifying

- Swift 6 contains an extensive list of merged proposals beyond the highlighted ones; the article intentionally does not enumerate them all (SRC: src-38 §Many more improvements). Likely needs another source.
- The new Synchronization library's atomic operations and mutex API are mentioned but not detailed (SRC: src-38 §Enhanced concurrency support). Likely needs another source.
- SE-409 "Access level on imports" is referenced but not detailed (SRC: src-38 §Manage dependency creep with access-level modifiers on import declarations). Likely needs another source.
- Existential `any` requirement is described as something Swift 6 "will eventually force" but timing/specifics are not given here (SRC: src-38 §FAQ). Likely needs another source.
