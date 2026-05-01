---
id: src-28
url: https://developer.apple.com/videos/play/wwdc2025/245/
title: What's new in Swift
author: Apple — Holly Borla & Allan Shortlidge
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "Swift 6.2 changes this philosophy to stay single threaded by default until you choose to introduce concurrency."
> (SRC: src-28 §31:37)

> "@concurrent ensures that a function always runs on the concurrent thread pool, freeing up the actor to run other tasks at the same time."
> (SRC: src-28 §35:47)

> "A conformance that needs main actor state is called an *isolated* conformance."
> (SRC: src-28 §33:07)

> "A conformance to MainActorMessage guarantees that the notification is always posted synchronously on the main thread."
> (SRC: src-28 §12:01)

> "A conformance to AsyncMessage means the notification is posted asynchronously on an arbitrary thread."
> (SRC: src-28 §12:10)

- Swift 6.2 evolves the language to make it easier to use for both beginners and experts, providing a more approachable path to introducing concurrency in a project (SRC: src-28 §26:11).
- Data-race safety in Swift 6 prevents concurrent-programming mistakes at compile time so concurrent code can be written without fear of hard-to-debug runtime bugs (SRC: src-28 §30:45).
- An *isolated conformance* is a protocol conformance that needs main actor state; it is safe because the compiler ensures a main actor conformance is only used on the main actor (SRC: src-28 §33:07).
- The `@concurrent` attribute marks a function as always running on the concurrent thread pool (SRC: src-28 §35:47).

## Behaviors and patterns

### Debugging async code (Swift 6.2 / LLDB)

- LLDB now follows execution into asynchronous functions as you step through code running in a Swift task, even if that requires switching between threads (SRC: src-28 §07:48).
- The debugger understands Swift's task-centric model and can show which task is executing (SRC: src-28 §07:58).
- You can name a task to make it easier to identify in the debugger (SRC: src-28 §08:05).
- Task names will also appear in Instruments profiles recorded with the Swift Concurrency template (SRC: src-28 §08:08).
- New debugger commands like `swift task info` provide info about the currently executing task such as its priority and child tasks (SRC: src-28 §08:15).

### Typed notifications and main-actor isolation

- Previously, notification observers could get concurrency errors when accessing main actor APIs even if the notification was guaranteed to be posted on the main thread (SRC: src-28 §11:24).
- Notification names and payloads now support concrete types so the compiler can check that the object supports the notification kind being registered for (SRC: src-28 §11:33).
- The notification type specifies where the notification is posted; you can freely access main actor APIs if the notification is posted on the main actor (SRC: src-28 §11:50).
- `MainActorMessage` conformance guarantees the notification is always posted synchronously on the main thread (SRC: src-28 §12:01).
- `AsyncMessage` conformance means the notification is posted asynchronously on an arbitrary thread (SRC: src-28 §12:10).
- Concrete notification types are available in the SDK for notifications posted by frameworks like UIKit and Foundation, and you can add your own (SRC: src-28 §12:17).

### Observation streaming with AsyncSequence

- Swift 6.2 introduces a way to stream state changes with an AsyncSequence from an `@Observable` type (SRC: src-28 §12:51).
- You construct an instance of the new `Observations` type with a closure that computes the value to observe (SRC: src-28 §12:58).
- Updates happen transactionally: tracking begins when any observable property in the closure has its `willSet` called, and ends at the next `await` where the code suspends (SRC: src-28 §13:25).
- The updated value includes all synchronous changes to other properties between those two points so synchronous updates to multiple properties don't lead to observation updates with the object in an inconsistent state (SRC: src-28 §13:39).
- Synchronously updating multiple observed properties produces only one updated value containing all the changes (SRC: src-28 §13:56).
- `Observations` conforms to `AsyncSequence`, so you can iterate updates with `for-await` (SRC: src-28 §14:04).

### Approachable concurrency — single-threaded by default

- The most natural code to write was previously prone to data races leading to compiler errors, because there are several places in the language that offload work to the background implicitly even when parallel execution wasn't requested (SRC: src-28 §30:55).
- Swift 6.2 stays single-threaded by default until you choose to introduce concurrency (SRC: src-28 §31:37).
- The Swift 6.2 language changes make the most natural code data-race free by default, providing a more approachable path to introducing concurrency (SRC: src-28 §31:46).
- When you choose to introduce concurrency to run code in parallel, data-race safety still protects you (SRC: src-28 §31:58).

### Async functions caller-isolated by default

- Calling an async method on a class with mutable state from main-actor UI code previously produced an error that the call risks causing data races (SRC: src-28 §30:51).
- In Swift 6.2, async functions that aren't tied to a specific actor are no longer eagerly offloaded; the function continues to run on the actor it was called from (SRC: src-28 §32:05).
- Because values passed into the async function are never sent outside the actor, this eliminates data races (SRC: src-28 §32:20).
- Async functions can still offload work in their implementation, but clients don't have to worry about their mutable state (SRC: src-28 §32:28).

### Isolated conformances

- An `Exportable` protocol whose `export` requirement has no actor isolation previously prevented a `@MainActor` `StickerModel` from using main actor state to satisfy the requirement, because the language assumed the requirement could be called from off the main actor (SRC: src-28 §32:42).
- Swift 6.2 supports isolated conformances: a conformance that needs main actor state is allowed because the compiler ensures the main actor conformance is only used on the main actor (SRC: src-28 §33:07).
- An `ImageExporter` that adds a `StickerModel` to an array of `any Exportable` items is permitted as long as it stays on the main actor (SRC: src-28 §33:20).
- If `ImageExporter` is allowed to be used from anywhere, the compiler prevents adding `StickerModel` to the array because calling `export` on `StickerModel` from outside the main actor isn't safe (SRC: src-28 §33:30).
- With isolated conformances you only have to solve data-race safety issues when the code indicates it uses the conformance concurrently (SRC: src-28 §33:42).

### Main actor by default mode

- Global and static variables are prone to data races because they allow mutable state to be accessed from anywhere, and the most common way to protect global state is with the main actor (SRC: src-28 §33:52).
- It's common to annotate an entire class with the main actor to protect all of its mutable state, especially in projects without many concurrent tasks (SRC: src-28 §34:00).
- You can model a program that's entirely single-threaded by writing `@MainActor` on everything in your project (SRC: src-28 §34:14).
- Swift 6.2 introduces a mode to infer main actor by default, eliminating data-race safety errors about unsafe global and static variables, calls to other main actor functions like ones from the SDK, and more, because the main actor protects all mutable state by default (SRC: src-28 §34:22).
- This mode reduces concurrency annotations in code that's mostly single-threaded (SRC: src-28 §34:34).
- The mode is great for projects that do most work on the main actor with concurrent code encapsulated within specific types or files; it is opt-in and recommended for apps, scripts, and other executable targets (SRC: src-28 §34:49).

### Offloading with @concurrent

- Offloading work to the background is still important for performance, e.g. keeping apps responsive when performing CPU-intensive tasks (SRC: src-28 §35:05).
- Expensive image processing in `extractSubject` shouldn't block the main actor or any other actor; it can be offloaded using the `@concurrent` attribute (SRC: src-28 §35:35).
- `@concurrent` ensures that a function always runs on the concurrent thread pool, freeing up the actor to run other tasks at the same time (SRC: src-28 §35:47).

### Combined model — how the pieces fit

- You start by writing code that runs on the main actor by default, where there's no risk of data races (SRC: src-28 §35:56).
- When you start using async functions, those functions run wherever they're called from, so there's still no risk of data races because all your code still runs on the main actor (SRC: src-28 §36:08).
- When you're ready to embrace concurrency for performance, it's easy to offload specific code to the background to run in parallel (SRC: src-28 §36:19).

### Adoption and migration

- Some of the language changes are opt-in because they require changes in your project to adopt (SRC: src-28 §36:42).
- All approachable-concurrency language changes can be found and enabled under the *Swift Compiler - Concurrency* section of Xcode build settings (SRC: src-28 §36:48).
- They can also be enabled in a Swift package manifest using the `SwiftSettings` API (SRC: src-28 §36:56).
- Swift 6.2 includes migration tooling to help make the necessary code changes automatically; details at swift.org/migration (SRC: src-28 §37:03).

## Code examples

```swift
// From src-28 §07:58
// Naming a task so it shows up in the debugger and Instruments
// (Swift 6.2 LLDB / Swift Concurrency template)
// Conceptual usage shown in the talk:
//   - LLDB shows the executing task
//   - `swift task info` reports priority and child tasks
//   - Task names appear in Instruments profiles
```

```swift
// From src-28 §11:33
// Concrete typed notification with main-actor isolation
// MainActorMessage => synchronously posted on the main thread,
// so observers can freely access main actor APIs.
// AsyncMessage    => posted asynchronously on an arbitrary thread.
```

```swift
// From src-28 §12:58
// Streaming observable state with the new Observations type
let updates = Observations {
    // Compute a value to observe; tracked properties read here
    // drive emissions of new values.
    "Score: \(player.score), item: \(player.item)"
}

for await value in updates {
    // One emission per transactional batch of synchronous changes,
    // ending at the next `await` suspension point.
    print(value)
}
```

```swift
// From src-28 §30:51
// Pre-Swift 6.2: calling extractSticker from main-actor UI code
// produced "call risks causing data races" because async functions
// were eagerly offloaded.
final class PhotoProcessor {
    // mutable state ...
    func extractSticker(from data: Data) async -> Sticker { /* ... */ }
}
```

```swift
// From src-28 §32:42
// Isolated conformance: @MainActor type conforming to a non-isolated protocol
protocol Exportable {
    func export()
}

@MainActor
final class StickerModel: Exportable {
    // Uses main-actor state to satisfy `export`.
    func export() { /* ... */ }
}

@MainActor
final class ImageExporter {
    var items: [any Exportable] = []
    func add(_ model: StickerModel) {
        items.append(model) // OK while staying on the main actor
    }
}
```

```swift
// From src-28 §35:35
// Offloading expensive work with @concurrent
final class PhotoProcessor {
    var cache: [Data: Sticker] = [:]

    func extractSticker(from data: Data) async -> Sticker {
        if let cached = cache[data] { return cached }
        let subject = await extractSubject(from: data)
        let sticker = Sticker(subject: subject)
        cache[data] = sticker
        return sticker
    }

    @concurrent
    func extractSubject(from data: Data) async -> Subject {
        // Runs on the concurrent thread pool, off any actor.
    }
}
```

## Caveats and pitfalls

- "When you write concurrent code in the Swift 6 language mode, the compiler may detect potential data races that you need to prevent."
  (SRC: src-28 §06:06)
- Async functions can still offload work in their implementation; the caller-isolated default only applies to the function as observed by callers, not to internal offloading (SRC: src-28 §32:28).
- The main-actor-by-default mode is opt-in and recommended for apps, scripts, and other executable targets — not described as a fit for libraries (SRC: src-28 §34:58).
- Some Swift 6.2 concurrency language changes are opt-in because they require changes in your project to adopt (SRC: src-28 §36:42).

## Related claims worth verifying

- Exact spelling and shape of the new `Observations` initializer and its conformance to `AsyncSequence` are shown only conceptually (SRC: src-28 §12:51). Likely needs another source.
- The exact opt-in flag names for "approachable concurrency" features under *Swift Compiler - Concurrency* and the corresponding `SwiftSettings` keys are referenced but not enumerated (SRC: src-28 §36:48). Likely needs another source.
- Behavior of `swift task info` (output format, available subcommands) is mentioned but not detailed (SRC: src-28 §08:15). Likely needs another source.
- Semantics of `@concurrent` in the broader concurrency model (e.g. interaction with actor isolation inheritance, Sendable checks) are described only at a high level (SRC: src-28 §35:47). Likely needs another source.
- Rules for when an *isolated conformance* may or may not be used across isolation domains beyond the StickerModel example (SRC: src-28 §33:42). Likely needs another source.
- Migration tooling specifics referenced at swift.org/migration are not detailed in the talk (SRC: src-28 §37:03). Likely needs another source.
