---
id: src-24
url: https://developer.apple.com/videos/play/wwdc2024/10169/
title: Migrate your app to Swift 6
author: Apple — Ben Cohen
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "The Swift 6 language mode introduces full enforcement of data isolation."
> (SRC: src-24 §03:19)

> "Reference types allow shared mutable state to be passed around and when you do that, you can break the mutual exclusion the actors provide by allowing them to both access shared state simultaneously."
> (SRC: src-24 §02:49)

> "Global variables are a source of shared mutable state, every bit of code in your program, no matter what thread it runs on, is able to read and write to this same variable."
> (SRC: src-24 §13:07)

- The compiler will prevent accidental sharing of state between tasks and actors, allowing refactoring or new functionality without worrying about introducing new concurrency bugs (SRC: src-24 §03:24).
- The Swift 6 language mode is opt-in for both existing and new projects (SRC: src-24 §03:38).
- `assumeIsolated` tells Swift that code is already running on a particular actor; it does not start a new task (SRC: src-24 §24:15).
- `@preconcurrency` on a protocol conformance is shorthand that assumes the call is on the actor the conforming type is isolated to and traps if it isn't (SRC: src-24 §25:13).
- `nonisolated(unsafe)` puts the burden on the programmer to ensure safety for a variable when an external mechanism (e.g., a dispatch queue) protects it (SRC: src-24 §14:54).
- Complete concurrency checking is a per-module setting that leaves the project in Swift 5 mode, but enables warnings for all code that would fail with Swift 6's enforced data isolation (SRC: src-24 §07:39).

## Behaviors and patterns

- The original CoffeeTracker app had ad-hoc concurrency: 3 concurrent queues — UI/model on the main queue, a background dispatch queue, and HealthKit completion handlers on arbitrary queues (SRC: src-24 §01:14).
- After adopting Swift concurrency, UI views and models ran on the main actor, background operations ran on dedicated actors, and actors communicated via thread-safe value types using async/await (SRC: src-24 §01:57).
- Even after refactoring to actors, programmers could still pass reference types (e.g., classes) between actors and reintroduce data races (SRC: src-24 §02:41).
- Swift 6 source compatibility guarantee: aside from very minor changes, your app should always build with the new compiler (SRC: src-24 §06:39).
- Recommended migration approach: do not perform Sendable / MainActor audits up front — let the compiler diagnostics guide you to places that need fixing, like a pair programmer (SRC: src-24 §07:01).
- Migration step-by-step process per target: (1) enable complete concurrency checking, (2) resolve all warnings, (3) enable Swift 6 mode (locks in changes, prevents regressions), (4) move to next target, (5) optionally do whole-app refactoring after enabling everywhere (SRC: src-24 §07:35).
- Advice: do not blend significant refactoring with enabling data race safety — do one at a time (SRC: src-24 §08:23).
- Data isolation is enabled on a per-target basis (SRC: src-24 §11:02).
- Start enabling complete checking on the UI layer (top-down): UI uses APIs like SwiftUI/UIKit guaranteed to run on the main thread, and you'll work with other modules that haven't been updated yet (SRC: src-24 §11:28).
- For a global `var` Sendable value, the compiler suggests options: (1) make it a `let` (immutable), (2) tie it to a global actor (e.g., `@MainActor`), (3) use `nonisolated(unsafe)` as a last resort (SRC: src-24 §13:37).
- Swift initializes global variables lazily on first use; in C/Objective-C they are initialized at startup which can hurt launch times (SRC: src-24 §16:03).
- Swift global variables are guaranteed to be created atomically: if two threads access simultaneously for the first time, only one initializes while the other blocks (SRC: src-24 §16:43).
- For a free function that calls main-actor-isolated state, the compiler offers a fix-it to put the function on the main actor (SRC: src-24 §17:39).
- `WKApplicationDelegate` is a protocol tied to the main actor, guaranteeing it will only be called on the main actor (SRC: src-24 §18:44).
- Many delegates and protocols (including SwiftUI's View protocol) have been annotated as main-actor in the latest SDKs that come with Xcode 16, so previously-needed `@MainActor` annotations may now be removable (SRC: src-24 §18:58).
- For a delegate callback whose protocol is non-isolated: option 1 — declare the conforming method `nonisolated`; option 2 — annotate the protocol itself `@MainActor` if you maintain it; option 3 — use `MainActor.assumeIsolated` if you know the call is on the main actor; option 4 — `@preconcurrency` shorthand on the conformance (SRC: src-24 §22:24).
- `assumeIsolated` traps and stops the program if the function is ever called from somewhere other than the asserted actor — better than a race that could corrupt user data (SRC: src-24 §24:43).
- Once a protocol is annotated `@MainActor`, the compiler warns that `@preconcurrency` on the conformance is no longer needed (SRC: src-24 §27:02).
- After enabling complete checking on a target, expect a flood of warnings (potentially hundreds or thousands); many stem from a few root issues — look for quick wins first (SRC: src-24 §27:43).
- A single change (e.g., making a global immutable, marking a type Sendable) can resolve many cascading warnings (SRC: src-24 §28:39).
- You don't have to fix all warnings in one sitting — toggling strict checking back off preserves the improvements you made while letting you ship (SRC: src-24 §29:24).
- For internal types Swift infers Sendable automatically; for public types, Swift requires explicit Sendable conformance because marking a type Sendable is a guarantee to clients (SRC: src-24 §32:27).
- Sending a value type (struct of immutable value-typed properties) between actors is safe once it conforms to Sendable (SRC: src-24 §32:15).
- For non-Sendable types you can either reason about safety and use `nonisolated(unsafe)`, or refactor (e.g., conform an enum to Sendable) (SRC: src-24 §34:01).
- For older delegate-based APIs (CoreLocation predates Swift concurrency), you can put the delegate type entirely on `@MainActor` so the manager is created on the main thread and callbacks come in on the main actor; then mark the callback `nonisolated` and wrap main-actor work in `MainActor.assumeIsolated` (SRC: src-24 §39:18).
- `CLLocationManager` documentation: the thread the delegate is called on is determined by the thread on which you created the manager — a dynamic property Swift cannot automatically enforce (SRC: src-24 §38:55).

## Code examples

```swift
// From src-24 §13:53
// Fix 1: make Sendable global immutable
let logger = Logger(...)
```

```swift
// From src-24 §14:29
// Fix 2: tie global to a global actor
@MainActor
var logger = Logger(...)
```

```swift
// From src-24 §14:54
// Fix 3: last resort, externally protected
nonisolated(unsafe) var logger = Logger(...)
```

```swift
// From src-24 §22:24
// Option: nonisolated method on a main-actor type
@MainActor
class Recaffeinater: CaffeineThresholdDelegate {
    nonisolated func caffeineLevel(at: ...) {
        Task { @MainActor in
            // do main-actor work
        }
    }
}
```

```swift
// From src-24 §24:15
// MainActor.assumeIsolated — assert + run main-actor code
nonisolated func caffeineLevel(at: ...) {
    MainActor.assumeIsolated {
        // code that needs main actor
    }
}
```

```swift
// From src-24 §25:20
// @preconcurrency shorthand
@MainActor
class Recaffeinater: @preconcurrency CaffeineThresholdDelegate {
    func caffeineLevel(at: ...) { /* ... */ }
}
```

```swift
// From src-24 §33:25
// Public type explicit Sendable conformance
public struct Drink: Sendable {
    // immutable value-typed properties
}
```

```swift
// From src-24 §39:35
// Older delegate API on @MainActor with assumeIsolated
@MainActor
class CoffeeLocationDelegate: NSObject, CLLocationManagerDelegate {
    init() {
        // create manager on main thread
        let manager = CLLocationManager()
        manager.delegate = self
    }

    nonisolated func locationManager(_ manager: CLLocationManager,
                                     didUpdateLocations locations: [CLLocation]) {
        MainActor.assumeIsolated {
            // main-actor work
        }
    }
}
```

## Caveats and pitfalls

- "Reference types allow shared mutable state to be passed around and when you do that, you can break the mutual exclusion the actors provide" (SRC: src-24 §02:49).
- "If I sent an instance of a class from one actor to another, it's still possible to get data races that could cause my program to crash, or worse, to corrupt user data" (SRC: src-24 §03:03).
- "Like other uses of the word 'unsafe' in Swift, this puts the burden on you to ensure safety for this variable. This should be a last resort" (SRC: src-24 §15:01).
- The trouble with delegates whose threading rules are captured only in documentation: it puts a lot of burden on the user to redispatch correctly, and forgetting to do so can easily cause data races (SRC: src-24 §20:35).
- A callback that happens to always be on the main queue today may change in a future framework version — local reasoning is what's missing without static guarantees (SRC: src-24 §21:01).
- "Trapping isn't something you want, but it's better than a race condition that could corrupt user's data" (SRC: src-24 §24:59).
- "Swift doesn't infer sendability for public types automatically for you... because marking a type sendable is a guarantee to your clients" (SRC: src-24 §32:47).
- Don't panic when complete concurrency checking generates hundreds of warnings — many share root causes (SRC: src-24 §28:02).
- Resist blending refactoring with enabling data race safety — too much change at once forces backtracking (SRC: src-24 §08:26).

## Related claims worth verifying

- Adding a timeout to an async sequence loop using Swift's structured concurrency and cancellation is mentioned but not demonstrated (SRC: src-24 §36:43). Likely needs another source.
- The previous WWDC 2021 talk on adopting Swift concurrency in CoffeeTracker is referenced as background (SRC: src-24 §00:42). Likely needs another source.
- swiftpackageindex.com tracks Swift 6 adoption in popular packages (SRC: src-24 §04:31). Out of scope but mentioned.
- Swift.org/migration hosts a guide with all migration strategies (SRC: src-24 §41:31). Likely needs another source.
- SwiftUI's View protocol is now tied to the main actor in Xcode 16 SDKs (SRC: src-24 §29:01). Likely worth confirming in official docs.
