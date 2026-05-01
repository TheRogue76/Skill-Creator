---
id: src-41
url: https://www.avanderlee.com/concurrency/concurrent-explained-with-code-examples/
title: "@concurrent explained with code examples"
author: Antoine van der Lee
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "Swift 6.2 introduced many changes during WWDC 2025, including a new @concurrent attribute we need when working with Swift Concurrency."
> (SRC: src-41 §@concurrent explained with code examples)

> "It's a way to switch off from an actor and let nonisolated methods run in a different isolation domain."
> (SRC: src-41 §@concurrent explained with code examples)

> "Since Swift 6.2, nonisolated asynchronous functions run on the caller's actor by default."
> (SRC: src-41 §How to use @concurrent in Swift Concurrency)

- `@concurrent` is the way out of `@MainActor` (or any actor) for asynchronous functions, given the new "MainActor all the things" direction (SRC: src-41 §@concurrent explained with code examples).
- The upcoming feature flag that enables the new caller-actor default for nonisolated async functions in Xcode 26 is `NonisolatedNonsendingByDefault` (SRC: src-41 §How to use @concurrent in Swift Concurrency).

## Behaviors and patterns

- `@concurrent` is only needed in Swift 6.2 and up; before that, the behavior of nonisolated asynchronous methods was different (SRC: src-41 §How to use @concurrent in Swift Concurrency).
- With the new behavior, calling a nonisolated async method from `@MainActor` runs the method on the main actor as well (SRC: src-41 §How to use @concurrent in Swift Concurrency).
- To use `@concurrent`, you must enable the upcoming feature flag (`NonisolatedNonsendingByDefault`) (SRC: src-41 §How to use @concurrent in Swift Concurrency).
- In the old (pre-6.2) behavior, a nonisolated async method called from `@MainActor` switches off the main actor and runs on a different (background) thread (SRC: src-41 §How to use @concurrent in Swift Concurrency).
- After enabling the flag, the same nonisolated async method runs on the caller's actor — e.g. on the main thread when called from `@MainActor` (SRC: src-41 §How to use @concurrent in Swift Concurrency).
- Annotating a nonisolated async method with `@concurrent` restores the "old" behavior, switching off from the `@MainActor` so the method runs in a different isolation domain (SRC: src-41 §Making use of @concurrent).
- The author uses a `Thread.currentThread` extension as a workaround for the compiler error "Class property 'current' is unavailable from asynchronous contexts" (SRC: src-41 §How to use @concurrent in Swift Concurrency).

## Code examples

```swift
// From src-41 §How to use @concurrent in Swift Concurrency
// Old (pre-Swift 6.2) behavior: nonisolated async method jumps off @MainActor.
class NotSendable {
    func performAsync() async {
        print("Task started on thread: \(Thread.currentThread)")
        // Current (old) situation: Task started on thread: <NSThread: 0x600003694d00>{number = 8, name = (null)}
    }
}

@MainActor
struct NewThreadingDemonstrator {

    func demonstrate() async {
        print("Starting on the main thread: \(Thread.currentThread)")
        // Prints: Starting on the main thread: <_NSMainThread: 0x6000006b4040>{number = 1, name = main}

        let notSendable = NotSendable()
        await notSendable.performAsync()

        /// Returning on the main thread.
        print("Resuming on the main thread: \(Thread.currentThread)")
        // Prints: Resuming on the main thread: <_NSMainThread: 0x6000006b4040>{number = 1, name = main}
    }
}
```

```swift
// From src-41 §How to use @concurrent in Swift Concurrency
// Convenience workaround for `Thread.current` being unavailable in async contexts.
extension Thread {
    /// A convenience method to print out the current thread from an async method.
    /// This is a workaround for compiler error:
    /// Class property 'current' is unavailable from asynchronous contexts; Thread.current cannot be used from async contexts.
    /// See: https://github.com/swiftlang/swift-corelibs-foundation/issues/5139
    public static var currentThread: Thread {
        return Thread.current
    }
}
```

```swift
// From src-41 §How to use @concurrent in Swift Concurrency
// New (Swift 6.2 with NonisolatedNonsendingByDefault enabled) behavior:
// nonisolated async method runs on the caller's actor (main thread here).
class NotSendable {
    func performAsync() async {
        print("Task started on thread: \(Thread.currentThread)")
        // Old situation: Task started on thread: <NSThread: 0x600003694d00>{number = 8, name = (null)}
        // New situation: Task started on thread: <_NSMainThread: 0x6000006b4040>{number = 1, name = main}
    }
}

@MainActor
struct NewThreadingDemonstrator {

    func demonstrate() async {
        print("Starting on the main thread: \(Thread.currentThread)")
        let notSendable = NotSendable()
        await notSendable.performAsync()
        print("Resuming on the main thread: \(Thread.currentThread)")
    }
}
```

```swift
// From src-41 §Making use of @concurrent
// Applying @concurrent restores the old behavior — the method jumps off @MainActor.
class NotSendable {
    @concurrent func performAsync() async {
        print("Task started on thread: \(Thread.currentThread)")
        // Task started on thread: <NSThread: 0x600003694d00>{number = 8, name = (null)}
    }
}
```

## Caveats and pitfalls

- "Changing the way nonisolated asynchronous functions run can have an impact on your code's performance. For example, you might suddenly block the main thread for a longer period of time."
  (SRC: src-41 §Why do we need a feature flag for this feature?)
- "Therefore, you need to consciously opt-in to this behavior and check your code to make sure you need to add @concurrent anywhere to restore performant behavior."
  (SRC: src-41 §Why do we need a feature flag for this feature?)
- "Yes, with most of the upcoming feature flags you can assume that it will eventually become the default. Therefore, you should take this as a sign that you need to migrate anywhere in the upcoming months."
  (SRC: src-41 §Will this ever be the default?)
- Swift 6.2 is still in development at time of writing; the final version awaits the final Xcode 26 (SRC: src-41 §Why it's better to wait for adoption).
- A migration tool is being worked on that will likely add the `@concurrent` attribute automatically, easing review of nonisolated async methods (SRC: src-41 §Why it's better to wait for adoption).

## Related claims worth verifying

- The article references a separate post "461 – Run nonisolated async functions on the caller's actor by default" for deeper detail on the pre-6.2 behavior change (SRC: src-41 §How to use @concurrent in Swift Concurrency). Likely needs another source.
- The phrase "@MainActor all the things" alludes to Swift 6.2's default actor isolation direction, but is not fully defined here (SRC: src-41 §@concurrent explained with code examples). Likely needs another source.
