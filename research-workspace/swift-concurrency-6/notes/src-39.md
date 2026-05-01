---
id: src-39
url: https://www.avanderlee.com/concurrency/approachable-concurrency-in-swift-6-2-a-clear-guide/
title: Approachable Concurrency in Swift 6.2: A Clear Guide
author: Antoine van der Lee
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "Approachable Concurrency is a term first introduced in one of Swift's vision documents to facilitate the adoption of async/await."
> (SRC: src-39 §Approachable Concurrency in Swift 6.2: A Clear Guide)

> "Approachable Concurrency is an actual thing. It's a build setting in Xcode, not just a statement. It's the result of a vision document, and many Swift 6.2 proposals relate to it."
> (SRC: src-39 §Approachable Concurrency in Swift 6.2: A Clear Guide)

> "When Swift talks about 'Approachable Concurrency', it's really about making data-race safety feel like a natural part of your day-to-day coding instead of a wall of errors you hit the moment you enable Swift 6 mode."
> (SRC: src-39 §What does 'Approachable Concurrency' mean?)

- The key idea is "progressive disclosure": Swift should only ask you to understand as much concurrency as you actually use (SRC: src-39 §What does 'Approachable Concurrency' mean?).
- Progressive disclosure path: first write sequential code, then sprinkle in async/await for APIs that suspend, and only when you intentionally introduce parallelism do you have to think about actors, sendability, and complete data-race safety (SRC: src-39 §What does 'Approachable Concurrency' mean?).

## Behaviors and patterns

- With Approachable Concurrency, code can start from a single-threaded, @MainActor-by-default world without drowning the project in annotations just to keep it compiling (SRC: src-39 §What does 'Approachable Concurrency' mean?).
- Approachable Concurrency treats a lot of "normal app code" as single-threaded by default, relaxes false-positive diagnostics, and makes async functions behave more like you'd intuitively expect (SRC: src-39 §How Approachable Concurrency changes your app's behavior).
- For example, code runs in the same isolation as the caller unless you explicitly opt out (SRC: src-39 §How Approachable Concurrency changes your app's behavior).
- It's very likely that projects will result in fewer compiler warnings & errors with Swift 6.2 and Approachable Concurrency turned on (SRC: src-39 §How Approachable Concurrency changes your app's behavior).
- Approachable Concurrency is enabled by default for new projects, but you must opt in for existing ones (SRC: src-39 §Enabled by default for new projects, opt-in for existing).
- The opt-in for existing projects exists because enabling it changes the behavior of existing code (SRC: src-39 §Enabled by default for new projects, opt-in for existing).
- Author recommends migrating each feature manually using the migration tooling so existing code updates to new features like `@concurrent` and you can apply relevant code changes manually (SRC: src-39 §Enabled by default for new projects, opt-in for existing).
- Approachable Concurrency is composed of multiple upcoming feature flags that can be enabled individually (SRC: src-39 §A closer look at the enabled upcoming features).
- `DisableOutwardActorInference` (SE-401, since Swift 5.9, always enabled in Swift 6 language mode): removes the rule where a property wrapper with global actor isolation (like @MainActor) could automatically apply that isolation to the entire type using it; starting in Swift 6, actor isolation must be explicitly declared on the type (SRC: src-39 §Disable Outward Actor Isolation Inference).
- `GlobalActorIsolatedTypesUsability` (SE-434, since Swift 6.0, always enabled in Swift 6 language mode): makes global-actor-isolated types (like `@MainActor` structs and classes) easier to use; lets you access `Sendable` properties more easily, automatically treats certain functions and closures as `@Sendable`, and safely allows capturing non-Sendable values in isolated closures (SRC: src-39 §Usability of global-actor-isolated types).
- `GlobalActorIsolatedTypesUsability` also fixes inheritance issues by letting subclasses add global actor isolation, as long as they don't become `Sendable` if it would be unsafe (SRC: src-39 §Usability of global-actor-isolated types).
- `InferIsolatedConformances` (SE-470, since Swift 6.2): allows types isolated to a global actor to conform to protocols in a way limited to their actor's context — e.g., a `@MainActor` class can conform to `Equatable` using an isolated conformance which works only when called from the main actor (SRC: src-39 §Global-actor isolated conformances).
- `InferIsolatedConformances` introduces checks to prevent these conformances from accidentally leaking across concurrency boundaries (SRC: src-39 §Global-actor isolated conformances).
- `InferSendableFromCaptures` (SE-418, since Swift 6.0, always enabled in Swift 6 language mode): automatically infers `@Sendable` for methods and key path literals when safe; if a method belongs to a `Sendable` type, you no longer need to manually mark partial or unapplied references as `@Sendable` (SRC: src-39 §Inferring `Sendable` for methods and key path literals).
- `InferSendableFromCaptures` also makes key paths only need to be `Sendable` when used in concurrent contexts, and allows explicitly marking key paths as `Sendable` when needed (SRC: src-39 §Inferring `Sendable` for methods and key path literals).
- `NonisolatedNonsendingByDefault` (SE-461, since Swift 6.2): runs nonisolated async functions on the caller's actor by default unless the function is explicitly marked `@concurrent` (SRC: src-39 §nonisolated(nonsending) by Default).
- In Xcode, you can search for "Approachable Concurrency" in build settings, but the author recommends searching for and enabling each upcoming feature individually (e.g., search for "nonisolated" to find the `NonisolatedNonsendingByDefault` toggle) (SRC: src-39 §Enabling Upcoming Features in Xcode).
- For Swift packages, Approachable Concurrency requires setting the Swift 6.2 tools version and manually enabling all relevant upcoming features in `swiftSettings` (SRC: src-39 §Enabling Approachable Concurrency for packages).

## Code examples

```swift
// From src-39 §Enabling Approachable Concurrency for packages
// swift-tools-version: 6.2
```

```swift
// From src-39 §Enabling Approachable Concurrency for packages
.target(
name: "YourPackageTarget",
swiftSettings: [
.enableUpcomingFeature("DisableOutwardActorInference"),
.enableUpcomingFeature("GlobalActorIsolatedTypesUsability"),
.enableUpcomingFeature("InferIsolatedConformances"),
.enableUpcomingFeature("InferSendableFromCaptures"),
.enableUpcomingFeature("NonisolatedNonsendingByDefault")
]
)
```

## Caveats and pitfalls

- "If you enable the Approachable Concurrency build Setting without manual migration, your code may suddenly behave differently."
  (SRC: src-39 §Enabled by default for new projects, opt-in for existing)
- The best example of behavior change is `NonisolatedNonsendingByDefault`, where nonisolated asynchronous methods suddenly run on the callee's actor instead of a new global executor; a manual migration would assign methods the `@concurrent` annotation before enabling (SRC: src-39 §Enabled by default for new projects, opt-in for existing).
- Author recommends migrating & enabling each upcoming feature individually for existing projects to avoid suddenly introducing unexpected behavior that causes code to run on a different thread than before (SRC: src-39 §Enabling Upcoming Features in Xcode).
- The pre-Swift-6 outward actor isolation inference behavior was "confusing and often surprising — changing one property could unexpectedly affect other code" (SRC: src-39 §Disable Outward Actor Isolation Inference).

## Related claims worth verifying

- Article mentions `@concurrent` as the explicit opt-out for `NonisolatedNonsendingByDefault` but only briefly defines its effect (SRC: src-39 §nonisolated(nonsending) by Default). Likely needs another source for full semantics.
- Article references a Swift "vision document" for Approachable Concurrency without naming or linking it (SRC: src-39 §Approachable Concurrency in Swift 6.2: A Clear Guide). Likely needs another source.
- Article notes a separate global executor used by nonisolated async methods prior to `NonisolatedNonsendingByDefault` but does not detail it (SRC: src-39 §Enabled by default for new projects, opt-in for existing). Likely needs another source.
