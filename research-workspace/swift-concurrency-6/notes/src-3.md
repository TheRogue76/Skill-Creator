---
id: src-3
url: https://developer.apple.com/documentation/swift/adoptingswift6
title: Adopting strict concurrency in Swift 6 apps | Apple Developer Documentation
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "Enable strict concurrency checking to find data races at compile time."
> (SRC: src-3 §Adopting strict concurrency in Swift 6 apps)

> "Strict concurrency checking in the Swift 6 language mode helps you find and fix data races at compile time."
> (SRC: src-3 §Overview)

- Overlapping access to shared mutable state creates the risk for data races (SRC: src-3 §Overview).
- Data races can cause your app to crash, misbehave, or corrupt user data (SRC: src-3 §Overview).
- Because data races depend on the ordering of concurrent operations, they can be very difficult to reproduce and debug (SRC: src-3 §Overview).
- Strict concurrency checking lets you confirm, when you compile your app, that its code is free from data races (SRC: src-3 §Overview).
- When you identify a data race, you fix it by eliminating overlapping access, shared access, or mutable state (SRC: src-3 §Overview).

## Behaviors and patterns

- Xcode 16 supports the new Swift 6 language mode, which uses strict checking for concurrency, and also still includes the Swift 5, 4.2, and 4 language modes (SRC: src-3 §Decide when to upgrade to strict checking).
- The Swift 6 language mode is opt-in: existing projects continue to build with their current language mode, and new projects default to the Swift 5 language mode (SRC: src-3 §Decide when to upgrade to strict checking).
- Adopting the Swift 6 language mode can significantly improve the quality of your app by catching mistakes in concurrent code at compile time (SRC: src-3 §Decide when to upgrade to strict checking).
- Adopting Swift 6 mode is especially useful if you're experiencing hard-to-reproduce crashes and want to methodically eliminate the risk of data races (SRC: src-3 §Decide when to upgrade to strict checking).
- If you're actively integrating more concurrency to improve responsiveness and performance, adopting the Swift 6 language mode can ensure those changes don't risk introducing new data races (SRC: src-3 §Decide when to upgrade to strict checking).
- If your app is organized into multiple modules, you can migrate your code one module at a time (SRC: src-3 §Decide when to upgrade to strict checking).
- It's usually easier to migrate the app first, and then migrate the modules it depends on (SRC: src-3 §Decide when to upgrade to strict checking).
- If you maintain a public Swift package, adopting the Swift 6 language mode helps your users who want to migrate their codebases too (SRC: src-3 §Decide when to upgrade to strict checking).
- You can follow adoption of the Swift 6 language in popular packages on `SwiftPackageIndex.com` (SRC: src-3 §Decide when to upgrade to strict checking).
- You can start using new features from Swift 6, like strict concurrency checking, before upgrading your project to the Swift 6 language mode (SRC: src-3 §Upgrade a project to Swift 6).
- To enable new language features, open build settings, choose Swift Compiler - Upcoming Features, then select Yes next to the features you want to adopt (SRC: src-3 §Upgrade a project to Swift 6).
- As you prepare to upgrade to the Swift 6 language version, you can increase the level of concurrency checking by changing the Strict Concurrency Checking build setting from Minimal to Complete (SRC: src-3 §Upgrade a project to Swift 6).
- To upgrade your project to the Swift 6 language mode, open build settings and choose Swift Compiler - Language > Swift Language Version (SRC: src-3 §Upgrade a project to Swift 6).
- Upgrading to the Swift 6 language mode enables all of the new language features that are part of Swift 6, including strict concurrency checking (SRC: src-3 §Upgrade a project to Swift 6).
- After upgrading, the list of upcoming features still includes a few features that will be part of a future Swift version, which are disabled by default in the Swift 6 language mode (SRC: src-3 §Upgrade a project to Swift 6).
- After turning on strict concurrency checking, you might see a large number of new compiler errors and warnings (SRC: src-3 §Upgrade a project to Swift 6).
- Fixing the data race in one part of your app often resolves multiple reported errors (SRC: src-3 §Upgrade a project to Swift 6).
- You don't have to fix all reported data races at once; you can fix some, switch back to Swift 5 language mode or minimal concurrency checking, and continue fixing the remaining data races later (SRC: src-3 §Upgrade a project to Swift 6).

## Caveats and pitfalls

- "Data races can cause your app to crash, misbehave, or corrupt user data."
  (SRC: src-3 §Overview)
- "Because data races depend on the ordering of concurrent operations, they can be very difficult to reproduce and debug."
  (SRC: src-3 §Overview)
- "After you turn on strict concurrency checking, you might see a large number of new compiler errors and warnings."
  (SRC: src-3 §Upgrade a project to Swift 6)

## Related claims worth verifying

- For information about the language-level concurrency model in Swift, the page refers to the Swift book at docs.swift.org/swift-book (SRC: src-3 §Overview). Likely needs another source for specifics.
- For information about how to migrate, including techniques for interoperating with code that hasn't yet migrated to strict checking, the page refers to swift.org/migration (SRC: src-3 §Upgrade a project to Swift 6). Likely needs another source.
