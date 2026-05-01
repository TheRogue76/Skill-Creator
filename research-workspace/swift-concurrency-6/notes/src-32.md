---
id: src-32
url: https://www.donnywals.com/what-is-approachable-concurrency-in-xcode-26/
title: What is Approachable Concurrency in Xcode 26?
author: Donny Wals
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "Xcode 26 allows developers to opt-in to several of Swift 6.2's features that will make concurrency more approachable to developers through a compiler setting called 'Approachable Concurrency' or `SWIFT_APPROACHABLE_CONCURRENCY`."
> (SRC: src-32 §Intro)

> "Approachable concurrency mostly means that Swift Concurrency will be more predictable in terms of compiler errors and warnings."
> (SRC: src-32 §Which settings are part of approachable concurrency?)

- The build setting key is `SWIFT_APPROACHABLE_CONCURRENCY` and is found by searching "approachable concurrency" or "approachable" in build settings (SRC: src-32 §How to enable approachable concurrency in Xcode?).

## Behaviors and patterns

- Approachable Concurrency defaults to `No` as of Xcode 26 Beta 2; the author notes this may change in future releases (SRC: src-32 §How to enable approachable concurrency in Xcode?).
- Under Swift 6 Language Version, all upcoming feature flags shown under "Swift Compiler - Upcoming Features" are set to `Yes` except `Infer isolated conformances` and `nonisolated(nonsending)` By Default (SRC: src-32 §How to enable approachable concurrency in Xcode?).
- Under Swift 5 Language Version (in projects created in Xcode 26), all five settings are `Yes` by default; projects originally created with Xcode 16 in Swift 5 mode do not have Approachable Concurrency on by default (SRC: src-32 §How to enable approachable concurrency in Xcode?).
- Setting `SWIFT_APPROACHABLE_CONCURRENCY` to `Yes` for a target opts the target in to all five upcoming features at once (SRC: src-32 §How to enable approachable concurrency in Xcode?).
- Newly created Swift Packages default to the Swift 6.2 toolchain and Swift 6 language mode, which means most approachable concurrency features are on by default; only `NonisolatedNonsendingByDefault` and `InferIsolatedConformances` need to be enabled manually via `swiftSettings` (SRC: src-32 §Enabling approachable concurrency in a Swift Package).
- For Swift 5 language mode packages, the equivalent of Approachable Concurrency requires enabling all five upcoming features: `NonisolatedNonsendingByDefault`, `InferIsolatedConformances`, `InferSendableFromCaptures`, `DisableOutwardActorInference`, `GlobalActorIsolatedTypesUsability` (SRC: src-32 §Enabling approachable concurrency in a Swift Package).
- The five features grouped under Approachable Concurrency are: `nonisolated(nonsending)` By Default, Infer Sendable for Methods and Key Path Literals, Infer Isolated Conformances, Global-actor-isolated Types Usability, and Disable Outward Actor Isolation Inference (SRC: src-32 §Which settings are part of approachable concurrency?).

### nonisolated(nonsending) By Default
- With `nonisolated(nonsending)` enabled, a `nonisolated async` function runs on the calling actor's executor by default, instead of always running on the global executor as before (SRC: src-32 §Understanding nonisolated(nonsending) By Default).
- This makes `nonisolated async` functions behave consistently with non-`async` `nonisolated` functions in terms of executor (SRC: src-32 §Understanding nonisolated(nonsending) By Default).
- The `@concurrent` declaration is part of this feature (SRC: src-32 §Understanding nonisolated(nonsending) By Default).

### Infer Sendable for Methods and Key Path Literals
- Functions of types that are `Sendable` are automatically considered `Sendable` themselves without forcing developers to jump through hoops (SRC: src-32 §Understanding Infer Sendable for Methods and Key Path Literals).
- Reduces spurious compiler complaints about key paths capturing non-Sendable state when no real data race is possible (SRC: src-32 §Understanding Infer Sendable for Methods and Key Path Literals).
- This feature is already part of Swift 6 and is enabled in Approachable Concurrency in the Swift 5 Language Version (the default) (SRC: src-32 §Understanding Infer Sendable for Methods and Key Path Literals).

### Infer Isolated Conformances
- In Swift 6, protocol conformances can be isolated to a specific global actor (SRC: src-32 §Understanding Infer Isolated Conformances).
- With this build setting on, a protocol conformance on a type isolated to a global actor will automatically be isolated to that same global actor (SRC: src-32 §Understanding Infer Isolated Conformances).
- This feature is enabled by SE-470 and resolves compiler errors that arise when, e.g., a `@MainActor`-isolated type conforms to `Decodable` without an isolated conformance (SRC: src-32 §Understanding Infer Isolated Conformances).

### Global-actor-isolated Types Usability
- This setting is always on under the Swift 6 Language Mode (SRC: src-32 §Understanding global-actor-isolated types usability).
- Reduces the need to mark properties as `nonisolated(unsafe)` by letting the compiler prove safety in cases where a non-Sendable property of a globally-isolated type can still be passed across isolation contexts (SRC: src-32 §Understanding global-actor-isolated types usability).
- Example: properties of a main-actor-isolated type can be passed to other isolation contexts because they can only be interacted with on the main actor anyway (SRC: src-32 §Understanding global-actor-isolated types usability).
- Also includes other compiler improvements that allow globally isolated types to use non-Sendable state due to the protection imposed by the global actor isolation (SRC: src-32 §Understanding global-actor-isolated types usability).

### Disable Outward Actor Isolation Inference
- Always on in Swift 6 language mode (SRC: src-32 §Understanding Disable outward actor isolation inference).
- Applies to code using property wrappers and is explained in depth in SE-0401 (SRC: src-32 §Understanding Disable outward actor isolation inference).
- Previously, using a property wrapper with an actor-isolated `wrappedValue` (e.g., `@StateObject` whose `wrappedValue` is `@MainActor`-isolated) caused the entire enclosing type to also be isolated to that actor (SRC: src-32 §Understanding Disable outward actor isolation inference).
- Concretely, before `View` was annotated `@MainActor`, using `@StateObject` in a `View` made the `View` struct `@MainActor`-isolated implicitly (SRC: src-32 §Understanding Disable outward actor isolation inference).
- Disabling this implicit outward isolation removes that surprising/confusing behavior (SRC: src-32 §Understanding Disable outward actor isolation inference).

## Code examples

```swift
// From src-32 §Enabling approachable concurrency in a Swift Package
swiftSettings: [
    .enableUpcomingFeature("NonisolatedNonsendingByDefault"),
    .enableUpcomingFeature("InferIsolatedConformances")
]
```

```swift
// From src-32 §Enabling approachable concurrency in a Swift Package (Swift 5 language mode package)
swiftSettings: [
    .swiftLanguageMode(.v5),
    .enableUpcomingFeature("NonisolatedNonsendingByDefault"),
    .enableUpcomingFeature("InferIsolatedConformances"),
    .enableUpcomingFeature("InferSendableFromCaptures"),
    .enableUpcomingFeature("DisableOutwardActorInference"),
    .enableUpcomingFeature("GlobalActorIsolatedTypesUsability"),
]
```

```swift
// From src-32 §Understanding Infer Isolated Conformances
@MainActor
struct MyModel: Decodable {
}
```

## Caveats and pitfalls

- Without `Infer Isolated Conformances`, a `@MainActor`-isolated type's `Decodable` conformance is not on the main actor, which can result in compiler errors (SRC: src-32 §Understanding Infer Isolated Conformances).
- The default `No` value for Approachable Concurrency in Xcode 26 Beta 2 may change in a future release (SRC: src-32 §How to enable approachable concurrency in Xcode?).
- Projects created with Xcode 16 in Swift 5 mode will not have Approachable Concurrency enabled by default after upgrading; this must be turned on manually (SRC: src-32 §How to enable approachable concurrency in Xcode?).

## Related claims worth verifying

- The `@concurrent` declaration is described as part of `nonisolated(nonsending)` but is not defined in this article; the author refers to a separate post on `@concurrent` (SRC: src-32 §Understanding nonisolated(nonsending) By Default). Likely needs another source.
- SE-470 is cited as the proposal enabling Infer Isolated Conformances but is not detailed here (SRC: src-32 §Understanding Infer Isolated Conformances). Likely needs another source.
- SE-0401 is referenced for Disable Outward Actor Isolation Inference but its full content is not in this article (SRC: src-32 §Understanding Disable outward actor isolation inference). Likely needs another source.
- The article mentions "your code running on the main actor by default for new projects created with Xcode 26" but does not describe that setting in detail (SRC: src-32 §Deciding whether you should opt-in). Likely needs another source.
