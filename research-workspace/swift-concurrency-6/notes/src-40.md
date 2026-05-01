---
id: src-40
url: https://www.avanderlee.com/concurrency/default-actor-isolation-in-swift-6-2/
title: Default Actor Isolation in Swift 6.2
author: Antoine van der Lee
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "Default Actor Isolation in Swift 6.2 allows you to run code on the @MainActor by default."
> (SRC: src-40 §Default Actor Isolation in Swift 6.2)

> "Default Actor Isolation is a new Swift compiler setting that alters the default behavior of concurrency isolation. Instead of assuming no isolation, like Swift did before, it now assumes that your code should run on the @MainActor unless you say otherwise."
> (SRC: src-40 §What is Default Actor Isolation?)

- The new compiler setting helps improve the approachability of data-race safety, which was a goal set in the Swift team's February 2025 vision document (SRC: src-40 §Default Actor Isolation in Swift 6.2).
- When a function or property is not explicitly marked `nonisolated` or assigned to another actor, Swift treats it as isolated to the MainActor under this setting (SRC: src-40 §What is Default Actor Isolation?).

## Behaviors and patterns

- New projects in Swift 6.2 are set to `@MainActor` isolation by default, while existing projects continue to use the old non-isolated setting (SRC: src-40 §Default Actor Isolation in Swift 6.2).
- The default isolation choice impacts the number of warnings and compiler errors developers see when migrating to Swift 6 and above (SRC: src-40 §Default Actor Isolation in Swift 6.2).
- Existing projects must opt in explicitly by changing the Swift Compiler setting in the Xcode Project build settings (SRC: src-40 §How to set the Default Actor Isolation to @MainActor).
- Enabling the setting causes declarations to default to `@MainActor` isolation unless explicitly marked `nonisolated` or assigned to a different actor (SRC: src-40 §How to set the Default Actor Isolation to @MainActor).
- Changing the setting in an Xcode project only affects that project; each Swift package must be updated separately via its `swiftSettings` (SRC: src-40 §Changing the Default Actor Isolation for Swift packages).
- The package's Swift tools version must be set to 6.2 to make the `defaultIsolation` setting available (SRC: src-40 §Changing the Default Actor Isolation for Swift packages).
- Without default actor isolation, the compiler assumes code is nonisolated and accessible from any thread, which produces many warnings and errors when code interacts with the UI or main-thread-only work (SRC: src-40 §How running on the @MainActor by default helps migration).
- Enabling `@MainActor` as the default reduces noise because much existing code (especially UI code) already assumes it is running on the main thread, so developers do not need to mark every method or property with `@MainActor` explicitly (SRC: src-40 §How running on the @MainActor by default helps migration).
- For UI-heavy apps, enabling this setting makes the transition to Swift 6's stricter concurrency model smoother (SRC: src-40 §How running on the @MainActor by default helps migration).
- The author recommends waiting to migrate until Xcode 26 because the Swift team is currently working on migration solutions, including changes related to `@concurrent` and other Swift 6.2 changes (SRC: src-40 §So, should I wait for migrating until Xcode 26?).
- The author suggests continuing migration with the latest Xcode 26 beta or downloading the newest Swift toolchain to access migration solutions as they become available (SRC: src-40 §So, should I wait for migrating until Xcode 26?).

## Code examples

```swift
// From src-40 §Changing the Default Actor Isolation for Swift packages
.target(
name: "DefaultActorIsolationPackage",
swiftSettings: [
/// You can add a new `defaultIsolation` Swift setting to any of your SPM targets.
.defaultIsolation(MainActor.self)
]
)
```

```swift
// From src-40 §Changing the Default Actor Isolation for Swift packages
// swift-tools-version: 6.2
// The swift-tools-version declares the minimum version of Swift required to build this package.
```

## Related claims worth verifying

- Source mentions a Swift team February 2025 vision document about approachability of data-race safety but does not link or quote it (SRC: src-40 §Default Actor Isolation in Swift 6.2). Likely needs another source.
- Source references `@concurrent` and a separate article about it, but does not define or explain it here (SRC: src-40 §So, should I wait for migrating until Xcode 26?). Likely needs another source.
