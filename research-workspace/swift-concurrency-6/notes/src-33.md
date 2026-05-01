---
id: src-33
url: https://www.donnywals.com/exploring-concurrency-changes-in-swift-6-2/
title: Exploring concurrency changes in Swift 6.2
author: Donny Wals
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "When a function is `nonisolated(nonsending)` it means that the function won't cross actor boundaries. Or, in a more practical sense, a `nonisolated(nonsending)` function will run on the caller's actor."
> (SRC: src-33 §Understanding nonisolated(nonsending))

> "By marking our function as `@concurrent`, we make sure that we always leave the caller's actor and create our own isolation context."
> (SRC: src-33 §Running code away from any actors with @concurrent)

- The `nonisolated(nonsending)` feature is introduced by SE-0461 (SRC: src-33 §Understanding nonisolated(nonsending)).
- At time of writing, `nonisolated(nonsending)` is gated behind an upcoming feature compiler flag called `NonisolatedNonsendingByDefault` (SRC: src-33 §Understanding nonisolated(nonsending)).
- `defaultIsolation` setting that runs code on the main actor by default is introduced by SE-0466 (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).

## Behaviors and patterns

- Apple's Swift 6.2 changes do not change the fundamentals of how concurrency works; they mainly change where code will run by default (SRC: src-33 §intro).
- Two main features change how Swift concurrency code works in 6.2: the `nonisolated(nonsending)` default feature flag, and running code on the main actor by default with `defaultIsolation` (SRC: src-33 §intro).
- In Swift 6.1 and earlier, a `nonisolated async` function on a class/struct will not run on any actor — it runs away from the main thread (SRC: src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier).
- In Swift 6.1 and earlier, calling a `nonisolated async` method on a non-Sendable instance owned by the main actor produces a compiler error about sending main actor-isolated values to a nonisolated instance method (SRC: src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier).
- The problem with the pre-6.2 model is that the `nonisolated async` function runs in its own isolation context concurrently with the main actor, allowing two isolation contexts to access the same non-Sendable instance simultaneously (SRC: src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier).
- A `nonisolated` non-async function always runs on the caller's actor; a `nonisolated async` function (pre-6.2) does not run on the main actor when called from main, and also does not run on main when called from a non-main location (SRC: src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier).
- Swift 6.2 aims to make async and non-async `nonisolated` functions behave the same way (SRC: src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier).
- With `NonisolatedNonsendingByDefault` enabled, every `nonisolated async` function is `nonisolated(nonsending)` by default unless specified otherwise — you don't have to write the attribute manually (SRC: src-33 §Understanding nonisolated(nonsending)).
- Under the new default, a `nonisolated async` function called from the main actor runs on the main actor; called from a non-actor context, it runs away from the main thread (SRC: src-33 §Understanding nonisolated(nonsending)).
- Adding `@MainActor` to a class makes its `loadUserPhotos` method always run on the main actor regardless of caller (SRC: src-33 §Understanding nonisolated(nonsending)).
- If a class is `@MainActor` and a method is marked `nonisolated`, the new default makes that method inherit the caller's actor (SRC: src-33 §Understanding nonisolated(nonsending)).
- The `@concurrent` keyword makes a function always leave the caller's actor and create its own isolation context — behaving like Swift 6.1 `nonisolated async` (SRC: src-33 §Running code away from any actors with @concurrent).
- `@concurrent` should only be applied to functions that are nonisolated; adding it to a method on an actor without `nonisolated` is not allowed per the proposal (SRC: src-33 §Running code away from any actors with @concurrent).
- At time of writing, both cases (with and without `nonisolated`) compile, and a `@concurrent` function that is not `nonisolated` acts like it is not isolated at runtime; the author expects this is a toolchain bug to be fixed (SRC: src-33 §Running code away from any actors with @concurrent).
- The author's opinion is that opting in to `NonisolatedNonsendingByDefault` is a good idea — fewer compiler errors in practice and helps remove main actor annotations (SRC: src-33 §How and when should you use NonisolatedNonSendingByDefault).
- Author advises against marking everything `@concurrent` defensively; not running everything concurrently makes code easier to reason about (SRC: src-33 §How and when should you use NonisolatedNonSendingByDefault).
- In Swift 6.1, code only runs on the main actor when explicitly told to — via `@MainActor` protocol annotation or explicit annotation on views/view models/objects (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- In Swift 6.2, running on the main actor can be made the default at the package level (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- Enabling `defaultIsolation` lets UI packages, app targets, and model packages automatically run code on the main actor unless explicitly opted out via `@concurrent` or own actors (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- `defaultIsolation` is enabled in `swiftSettings` or by passing as a compiler argument; valid values are `MainActor.self` (run on main by default) or `nil` (keep existing behavior); omitting the setting also keeps existing behavior (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- `defaultIsolation` does not have to be used alongside `NonisolatedNonsendingByDefault`, but the author used both in his experiments (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- With `defaultIsolation` set to main actor, Swift infers every object to have an `@MainActor` annotation unless explicitly specified otherwise (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- To opt-out of main actor inference for a specific function, mark it `nonisolated`; to ensure it never runs on the main actor, combine `@concurrent` with `nonisolated` (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- Opt-out of main actor inference must be done per function/property; you cannot opt-out for an entire type (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- Your own actors do not start running on the main actor under `defaultIsolation`, and types annotated with custom global actors are not impacted (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- Author's recommendation: for app targets, UI packages, and packages mainly holding view models, going main actor by default is the right choice (SRC: src-33 §Should you opt-in to defaultIsolation?).
- Author suggests handling friction from whole-object main-actor inference by adding dedicated async packages (SRC: src-33 §Should you opt-in to defaultIsolation?).

## Code examples

```swift
// From src-33 §Understanding nonisolated(nonsending) (Package.swift snippet)
.executableTarget(
    name: "SwiftChanges",
    swiftSettings: [
        .enableExperimentalFeature("NonisolatedNonsendingByDefault")
    ]
)
```

```swift
// From src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier
class NetworkingClient {
    func loadUserPhotos() async throws -> [Photo] {
        // ...
    }
}
```

```swift
// From src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier
struct SomeView: View {
    let network = NetworkingClient()

    var body: some View {
        Text("Hello, world")
            .task { await getData() }
    }

    func getData() async {
        do {
            // sending 'self.network' risks causing data races
            let photos = try await network.loadUserPhotos()
        } catch {
            // ...
        }
    }
}
```

```swift
// From src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier
// this function will _always_ run on the caller's actor
nonisolated func nonIsolatedSync() {}

// this function is isolated to an actor so it always runs on that actor (main in this case)
@MainActor func isolatedSync() {}

// this function will _never_ run on any actor (it runs on a bg thread)
nonisolated func nonIsolatedAsync() async {}

// this function is isolated to an actor so it always runs on that actor (main in this case)
@MainActor func isolatedAsync() async {}
```

```swift
// From src-33 §Understanding nonisolated(nonsending)
@MainActor
class NetworkingClient {
    func loadUserPhotos() async throws -> [Photo] {
        return [Photo()]
    }
}
```

```swift
// From src-33 §Understanding nonisolated(nonsending)
@MainActor
class NetworkingClient {
    nonisolated func loadUserPhotos() async throws -> [Photo] {
        return [Photo()]
    }
}
```

```swift
// From src-33 §Running code away from any actors with @concurrent
@MainActor
class NetworkingClient {
    @concurrent
    nonisolated func loadUserPhotos() async throws -> [Photo] {
        return [Photo()]
    }
}
```

```swift
// From src-33 §Running code away from any actors with @concurrent
actor SomeGenerator {
    // not allowed
    @concurrent
    func randomID() async throws -> UUID {
        return UUID()
    }

    // allowed
    @concurrent
    nonisolated func randomID() async throws -> UUID {
        return UUID()
    }
}
```

```swift
// From src-33 §Exploring Swift 6.2's defaultIsolation options
swiftSettings: [
    .defaultIsolation(MainActor.self),
    .enableExperimentalFeature("NonisolatedNonsendingByDefault")
]
```

```swift
// From src-33 §Exploring Swift 6.2's defaultIsolation options
@Observable
class Person {
    var myValue: Int = 0
    let obj = TestClass()

    // This function will _always_ run on main
    // if defaultIsolation is set to main actor
    func runMeSomewhere() async {
        MainActor.assertIsolated()
        // do some work, call async functions etc
    }
}
```

```swift
// From src-33 §Exploring Swift 6.2's defaultIsolation options
// This function will run on the caller's actor
nonisolated func runMeSomewhere() async {
    MainActor.assertIsolated()
    // do some work, call async functions etc
}
```

```swift
// From src-33 §Exploring Swift 6.2's defaultIsolation options
// This function will run on the caller's actor
@concurrent
nonisolated func runMeSomewhere() async {
    MainActor.assertIsolated()
    // do some work, call async functions etc
}
```

## Caveats and pitfalls

- "sending main actor-isolated 'self.network' to nonisolated instance method 'loadUserPhotos()' risks causing data races between nonisolated and main actor-isolated uses" (SRC: src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier).
- Multiple isolation contexts having access to the same object can lead to data races if the object isn't sendable (SRC: src-33 §Exploring the problem with nonisolated in Swift 6.1 and earlier).
- Behavior of `nonisolated` async vs non-async in Swift 6.1 is "inconsistent and confusing for folks" (SRC: src-33 §Understanding nonisolated(nonsending)).
- Doing everything asynchronously on a background thread is "relatively expensive, often doesn't improve performance, and it makes your code a lot harder to reason about" (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- Under `defaultIsolation = MainActor.self`, an unmarked `nonisolated async` function inheriting caller's actor is "probably wasn't intended at all" — author warns that observable classes driving UI typically should be on the main actor (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options).
- The `@concurrent` on actor methods without `nonisolated` currently compiles but is suspected to be a toolchain bug; the proposal is clear that `@concurrent` should only apply to nonisolated functions (SRC: src-33 §Running code away from any actors with @concurrent).
- Whole-object main-actor inference under `defaultIsolation` "seems like something that might cause friction down the line" (SRC: src-33 §Should you opt-in to defaultIsolation?).

## Related claims worth verifying

- SE-0461 introduces `nonisolated(nonsending)` (SRC: src-33 §Understanding nonisolated(nonsending)). Likely needs the proposal text as a primary source.
- SE-0466 introduces `defaultIsolation` (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options). Likely needs the proposal text as a primary source.
- Apple's "vision documents" motivating the 6.2 concurrency changes (SRC: src-33 §intro). Likely needs Swift Evolution vision docs as another source.
- Behavior/availability of `MainActor.assertIsolated()` used in examples (SRC: src-33 §Exploring Swift 6.2's defaultIsolation options). Likely needs Apple docs.
