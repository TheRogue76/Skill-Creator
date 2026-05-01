---
id: src-21
url: https://developer.apple.com/videos/play/wwdc2022/110351/
title: Eliminate data races using Swift Concurrency
author: Apple — Doug Gregor
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "The Sendable protocol is used to describe types that can safely be shared across different isolation domains, without creating data races."
> (SRC: src-21 §04:33)

> "Actors provide a way to isolate state that can be accessed by different tasks, but in a coordinated manner that eliminates data races."
> (SRC: src-21 §10:13)

> "No-isolated code is code that does not run on any actor at all."
> (SRC: src-21 §13:52)

- Swift Concurrency is presented holistically as a way of structuring programs to use concurrency efficiently without introducing data races (SRC: src-21 §00:32).
- Isolation is one of the key ideas of Swift's concurrency model, ensuring data is not shared in a manner that can introduce data races (SRC: src-21 §01:02).
- Tasks (the "boats" analogy) are asynchronous, sequential workers whose work can be suspended at any number of `await` operations; they are self-contained with their own resources (SRC: src-21 §01:29).
- Value types (structs/enums) maintain isolation because mutations have only local effects — copying produces independent values (SRC: src-21 §03:01).
- Sendable conformance can be written on a type; e.g., `Pineapple` (struct) conforms because it is a value type, but `Chicken` (class) cannot because it is an unsynchronized reference type (SRC: src-21 §04:43).
- Sendable is modeled as a protocol so it can describe places where data is shared across isolation domains (SRC: src-21 §04:58).
- The `Task` struct's `Success` (result type) must conform to `Sendable`, which is what enforces Sendable on returned values (SRC: src-21 §05:25).
- Sendable constraints should be used on generic parameters whose values will be passed across different isolation domains (SRC: src-21 §05:37).
- The Swift compiler acts as a "customs inspector" ensuring only Sendable types are exchanged when tasks/actors meet (SRC: src-21 §06:00).
- Sendable types must be "correct by construction" and cannot allow shared data to be smuggled through them (SRC: src-21 §06:28).
- Structs/enums can be Sendable so long as all of their instance data is also Sendable (SRC: src-21 §06:44).
- Sendable propagates through collections and other generic types via conditional conformance — e.g., an array of Sendable is Sendable, so a `Crate` of pineapples is Sendable (SRC: src-21 §06:51).
- Sendable conformance can be inferred by the compiler for non-public types (SRC: src-21 §07:04).
- Classes can only be made Sendable under very narrow circumstances, e.g., a `final` class that has only immutable storage (SRC: src-21 §07:35).
- A reference type that does its own internal synchronization (e.g., uses a lock consistently) is conceptually Sendable but the compiler cannot reason about it; use `@unchecked Sendable` to disable the compiler's checking (SRC: src-21 §07:53).
- Task creation captures values from the original task into the new task and requires Sendable checking on those captures to avoid data races (SRC: src-21 §08:21).
- The closure passed to `Task { ... }` is inferred to be a Sendable closure; this can be written explicitly with `@Sendable` (SRC: src-21 §08:51).
- `@Sendable` on a function type indicates the function type conforms to the Sendable protocol; values of that function type can be passed to other isolation domains and called there without introducing data races on captured state (SRC: src-21 §09:01).
- Function types and tuples are special: normally function types cannot conform to protocols, but Sendable is special because the compiler validates the semantic requirements; tuples of Sendable types also conform to Sendable (SRC: src-21 §09:23).
- Actors are the "islands" — self-contained with their own state, isolated from everything else; to access that state, code needs to be running on the island (SRC: src-21 §10:26).
- Only one boat (task) can visit an actor (island) at a time, ensuring no concurrent access to the actor's state (SRC: src-21 §11:02).
- Entering an actor is a potential suspension point marked by `await` because the boat may have to wait its turn (SRC: src-21 §11:11).
- Sendable checking applies at boat↔island interactions to ensure non-Sendable types do not pass between them (SRC: src-21 §11:34).
- Actors are reference types but, unlike classes, they isolate all of their properties and code to prevent concurrent access; therefore all actor types are implicitly Sendable (SRC: src-21 §12:11).
- Actor isolation is determined by context: instance properties of an actor are isolated to that actor; instance methods on the actor or in an extension of the actor are also isolated by default (SRC: src-21 §12:46).
- Non-Sendable closures (e.g., the closure passed to `reduce`) stay on the actor and are actor-isolated when used in an actor-isolated context (SRC: src-21 §13:03).
- The `Task` initializer inherits actor isolation from its context, so the created task is scheduled on the same actor (SRC: src-21 §13:14).
- A detached task does not inherit actor isolation; its closure is non-isolated, so it must `await` to access actor-isolated state (SRC: src-21 §13:23).
- The `nonisolated` keyword can be applied to a function within an actor to explicitly make it non-isolated (placing it outside the actor) (SRC: src-21 §13:56).
- Non-isolated async code always runs on the global cooperative pool — i.e., out on the open sea, requiring you to leave the island to do the work (SRC: src-21 §14:20).
- Non-isolated synchronous code knows nothing about boats/islands/concurrency; when called from an actor it stays on the actor (the island) and is free to operate on actor-isolated values such as a chicken from the flock (SRC: src-21 §14:47).
- "Most Swift code is like this: synchronous, non-isolated to any actor, and only operates on the parameters it's been given, so it stays in the isolation domain where it is called." (SRC: src-21 §15:23)
- The main actor represents the main thread where all UI drawing and interaction occurs; UI code must run on the main actor's island (SRC: src-21 §16:09).
- The main actor is "big" because it contains a lot of UI-related state and code, but it still only runs one job at a time (SRC: src-21 §16:32).
- Isolation to the main actor is expressed with the `@MainActor` attribute, applicable to functions, closures, or types (SRC: src-21 §17:00).
- The Swift compiler guarantees that main-actor-isolated code only executes on the main thread, using the same mechanism as other actor mutual exclusion (SRC: src-21 §17:16).
- Calling a main-actor-isolated function from a non-main-actor context requires `await` to account for switching to the main actor (SRC: src-21 §17:28).
- References to main-actor classes are themselves Sendable because their data is isolated, making `@MainActor` suitable for view controllers/views shared with other tasks/actors (SRC: src-21 §17:58).

## Behaviors and patterns

- Returning a non-Sendable value (e.g., `Chicken`) from a `Task` produces an error because `Task.Success` requires `Sendable` (SRC: src-21 §05:06).
- A `Coop` containing an array of non-Sendable `Chicken` cannot be Sendable; the compiler emits an error indicating the type cannot be safely shared (SRC: src-21 §07:15).
- Attempting to make a `Chicken` class Sendable when it has mutable state produces an error (SRC: src-21 §07:46).
- The compiler emits an error if a non-Sendable type is captured by a `Task { }` closure across the task creation boundary (SRC: src-21 §08:41).
- Adding a chicken from a boat to an island's flock would create two references to the same non-Sendable chicken across isolation domains; the compiler rejects this (SRC: src-21 §11:47).
- Removing a non-Sendable chicken from an actor onto a boat is also rejected by Sendable checking (SRC: src-21 §12:00).
- Non-isolated async code that tries to take a non-Sendable value (e.g., a `Chicken`) off the island triggers a compiler diagnostic for the potential data race (SRC: src-21 §14:33).
- Recommended app architecture: views/view-controllers on the main actor; other program logic separated using other actors for shared state and tasks for independent work, shuttling between them as needed (SRC: src-21 §18:26).
- Swift Concurrency eliminates low-level data races (data corruption); high-level data races (unexpected program state across `await`s) still must be reasoned about (SRC: src-21 §19:08).
- Actors run only one task at a time, but at `await` they may run other tasks; this prevents deadlocks but requires you to consider invariants around `await` (SRC: src-21 §19:24).
- Multiple `await`s against the same actor's state should not assume that state is unchanged between them — between awaits, the actor can do other (e.g., higher-priority) work (SRC: src-21 §21:17).
- The compiler will reject an outright attempt to modify state on another actor (e.g., `island.food = …` directly via await) (SRC: src-21 §21:42).
- Recommended fix for the deposit example: rewrite the operation as synchronous code on the actor itself so it runs uninterrupted (SRC: src-21 §21:45).
- Design guidance: think of actor operations as synchronous, transactional operations that leave the actor in a good state on exit; build async actor operations primarily by composing those synchronous transactional ops, and ensure invariants hold at each `await` (SRC: src-21 §22:09).
- Actors execute the highest-priority work first to keep the system responsive; this eliminates priority inversions and is a significant difference from serial Dispatch queues, which execute strictly FIFO (SRC: src-21 §23:02).
- Actors are not the right tool for ordering; use tasks (which run beginning-to-end) and `AsyncStream` (which can be shared with multiple producers, iterated with `for-await-in`) to order events (SRC: src-21 §23:38).

## Code examples

```swift
// From src-21 §02:31
struct Pineapple {
    var weight: Double
    var ripeness: Ripeness
}
```

```swift
// From src-21 §03:18
class Chicken {
    // beautiful creatures with their own unique personalities
    // (modeled as a class)
}
```

```swift
// From src-21 §07:35
// Final class with only immutable storage can be Sendable
final class ImmutableExample: Sendable {
    let value: Int = 0
}
```

```swift
// From src-21 §07:53
// Reference types that do their own internal synchronization
// can be marked @unchecked Sendable to opt out of compiler checks
final class LockedBox: @unchecked Sendable {
    // uses a lock consistently
}
```

```swift
// From src-21 §08:51 — Sendable closure (explicit form)
Task { @Sendable in
    // ...
}
```

```swift
// From src-21 §13:56 — nonisolated within an actor
actor Island {
    nonisolated func describe() -> String { /* ... */ }
}
```

```swift
// From src-21 §17:00 — MainActor on a function
@MainActor
func updateView() {
    // runs on the main thread
}
```

```swift
// From src-21 §21:45 — rewrite deposit as synchronous actor code
extension Island {
    func deposit(pineapples: [Pineapple]) {
        // synchronous on the actor, runs without interruption
        food += pineapples
    }
}
```

## Caveats and pitfalls

- "Be careful with this, because smuggling mutable state through @unchecked Sendable undermines the data race safety guarantees Swift is providing."
  (SRC: src-21 §08:12)
- "You have to be careful not to put too much or long-running work on the main actor, because it can make your UI unresponsive."
  (SRC: src-21 §16:51)
- High-level data races: between two `await`s against the same actor, state can change because the actor can run other higher-priority work in between (SRC: src-21 §21:17).
- Actors do not provide FIFO ordering — they prioritize highest-priority work, which differs from serial Dispatch queues (SRC: src-21 §23:28).

## Strict concurrency checking (build settings)

- Swift 5.7 introduced a build setting to specify how strictly the compiler checks for Sendability (SRC: src-21 §24:33).
- `Minimal` is the default and only diagnoses places where something has explicitly been marked Sendable; it behaves similarly to Swift 5.5/5.6 (SRC: src-21 §24:44).
- Under `Minimal`, Sendable-related problems are presented as warnings (not errors) in Swift 5 to make them easier to address one by one (SRC: src-21 §25:09).
- `Targeted` enables Sendable checking for code that has already adopted Swift Concurrency features (async/await, tasks, actors) — e.g., catching captures of non-Sendable values into a newly created task (SRC: src-21 §25:22).
- `@preconcurrency` on an import temporarily disables Sendable warnings for types coming from that module (e.g., `FarmAnimals.Chicken`) (SRC: src-21 §25:45).
- Once the imported module adopts Sendable: if `Chicken` becomes Sendable, the `@preconcurrency` attribute can be removed; if it is known non-Sendable, the warning returns, indicating your assumptions were wrong (SRC: src-21 §26:17).
- `Complete` checking approximates the intended Swift 6 semantics to completely eliminate data races, applying checks to all code in the module (SRC: src-21 §26:47).
- Under `Complete`, even non-Swift-Concurrency code (e.g., dispatch queue `async`, which takes a `@Sendable` closure) is checked, surfacing data races where non-Sendable values are captured (SRC: src-21 §27:07).
- Marking a closure parameter `@Sendable` propagates the requirement to all callers (e.g., `doWork`'s callers must now provide a Sendable closure), enabling more checking and surfacing further races (SRC: src-21 §27:31).
- Recommended path: adopt Swift's concurrency model to architect the app for data race safety, then progressively enable stricter checking; use `@preconcurrency` to suppress warnings on imports until those modules adopt stricter checking (SRC: src-21 §28:00).

## Related claims worth verifying

- The "Visualize and Optimize Swift Concurrency" talk is referenced for tooling but not detailed here (SRC: src-21 §18:57). Likely needs another source.
- 2021 WWDC talks are referenced for the mechanics of individual Swift Concurrency language features (SRC: src-21 §00:23). Likely needs another source.
- Exact semantics of `AsyncStream` (sharing with multiple producers, ordering guarantees) are mentioned but not fully specified (SRC: src-21 §23:54). Likely needs another source.
