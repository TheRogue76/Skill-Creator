---
id: src-18
url: https://developer.apple.com/videos/play/wwdc2021/10133/
title: Protect mutable state with Swift actors
author: Apple — Dario Rexin & Doug Gregor
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "Data races occur when two separate threads concurrently access the same data and at least one of those accesses is a write."
> (SRC: src-18 §00:29)

> "Actors are a synchronization mechanism for shared mutable state."
> (SRC: src-18 §04:43)

> "An actor has its own state and that state is isolated from the rest of the program. The only way to access that state is by going through the actor. And whenever you go through the actor, the actor's synchronization mechanism ensures that no other code is concurrently accessing the actor's state."
> (SRC: src-18 §04:47)

> "The primary distinguishing characteristic of actor types is that they isolate their instance data from the rest of the program and ensure synchronized access to that data."
> (SRC: src-18 §05:45)

> "Actor reentrancy prevents deadlocks and guarantees forward progress, but it requires you to check your assumptions across each await."
> (SRC: src-18 §12:08)

> "Nonisolated means that this method is treated as being outside the actor, even though it is, syntactically, described on the actor."
> (SRC: src-18 §14:46)

> "A Sendable type is one whose values can be shared across different actors. If you copy a value from one place to another, and both places can safely modify their own copies of that value without interfering with each other, the type can be Sendable."
> (SRC: src-18 §18:38)

> "The main actor is an actor that represents the main thread."
> (SRC: src-18 §25:02)

- Actor isolation is fundamental to the behavior of actor types (SRC: src-18 §13:03).
- Actor isolation is guaranteed by the Swift language model through asynchronous interactions from outside the actor (SRC: src-18 §13:08).
- The main actor differs from a normal actor in two important ways: it performs all of its synchronization through the main dispatch queue, and code/data that needs to be on the main thread is scattered across SwiftUI, AppKit, UIKit, system frameworks, views, view controllers, and UI-facing parts of data models (SRC: src-18 §25:10).
- From a runtime perspective, the main actor is interchangeable with using DispatchQueue.main (SRC: src-18 §25:16).

## Behaviors and patterns

- Data races require nonlocal reasoning because the data accesses causing the race might be in different parts of the program, and they are nondeterministic because the OS scheduler might interleave concurrent tasks differently each run (SRC: src-18 §01:22).
- Data races are caused by shared mutable state; if data doesn't change or isn't shared across multiple concurrent tasks, you can't have a data race on it (SRC: src-18 §01:38).
- One way to avoid data races is to eliminate shared mutable state by using value semantics; with value types all mutation is local, and `let` properties of value-semantic types are truly immutable (SRC: src-18 §01:49).
- The majority of types in Swift's standard library have value semantics, including collection types like Dictionary and Array (SRC: src-18 §02:44).
- Synchronization primitives (atomics, locks, serial dispatch queues) all share the weakness that they require careful discipline every single time, or you end up with a data race (SRC: src-18 §04:17).
- With actors, mutual exclusion is a fundamental guarantee provided by Swift; you can't forget to perform synchronization because Swift will produce a compiler error if you try (SRC: src-18 §05:12).
- Actors are a new kind of type in Swift; they can have properties, methods, initializers, subscripts, conform to protocols, and be augmented with extensions; like classes, they are reference types because the purpose of actors is to express shared mutable state (SRC: src-18 §05:22).
- A synchronous method on an actor (like `increment`) runs to completion without any other code executing on the actor (SRC: src-18 §06:11).
- When two concurrent tasks call into the same actor, one gets there first and the other waits its turn; if the actor is busy your code suspends so the CPU can do other work, and resumes when the actor becomes free (SRC: src-18 §07:04).
- The `await` keyword indicates that the asynchronous call to the actor might involve a suspension (SRC: src-18 §07:41).
- A method defined in an extension of an actor is inside the actor and can directly access the actor's state and synchronously call other methods on the actor — no `await` is required (SRC: src-18 §08:05).
- Synchronous code on the actor always runs to completion without being interrupted, so you can reason about synchronous code sequentially (SRC: src-18 §08:31).
- Whenever an `await` occurs, the function can be suspended at that point, giving up its CPU so other code can execute; at resumption, overall program state will have changed, so don't carry assumptions across `await` (SRC: src-18 §09:18).
- Carrying assumptions about state across an `await` can lead to bugs even without low-level data races (e.g. cache being repopulated by another concurrent task during a download) (SRC: src-18 §10:18).
- Design well for reentrancy: perform mutation of actor state within synchronous code, ideally within a synchronous function so all state changes are well-encapsulated; restore consistency before an `await` (SRC: src-18 §12:16).
- A static method on an actor has no `self` instance and is therefore not isolated to the actor; it is fine if it only accesses immutable state (SRC: src-18 §13:48).
- A non-async protocol requirement (like `Hashable`'s `hash(into:)`) cannot maintain actor isolation, so the conformance is not allowed unless the implementing method is `nonisolated` (SRC: src-18 §14:28).
- `nonisolated` methods cannot reference mutable state on the actor; they can reference immutable state like an ID number, but accessing mutable state (e.g. an array of books on loan) produces an error (SRC: src-18 §15:02).
- A closure formed within an actor-isolated function can itself be actor-isolated (e.g. a closure passed to `reduce` running synchronously) and can call actor-isolated methods without `await` (SRC: src-18 §15:55).
- A detached task executes its closure concurrently with other work the actor is doing, so the closure cannot be on the actor; calls into the actor from inside it must use `await` (SRC: src-18 §16:30).
- Value types are Sendable because each copy is independent; actor types are Sendable because they synchronize access to their mutable state; classes can be Sendable only if carefully implemented — e.g. only immutable data, or internal synchronization with a lock (SRC: src-18 §18:56).
- Most classes are neither immutable nor self-synchronizing and cannot be Sendable (SRC: src-18 §19:29).
- Sendable is a protocol; you state conformance like other protocols and Swift checks that the type makes sense as Sendable (SRC: src-18 §20:09).
- A struct can be Sendable only if all of its stored properties are Sendable; if a property type (e.g. an `Author` class) is not Sendable, Swift produces a compiler error (SRC: src-18 §20:22).
- For generic types, Sendable can depend on generic arguments; conditional conformance propagates Sendable (e.g. a Pair is Sendable when both arguments are Sendable; an Array of Sendable is itself Sendable) (SRC: src-18 §20:43).
- A Sendable closure cannot capture a mutable local variable (would allow data races); anything captured must be Sendable; a synchronous Sendable closure cannot be actor-isolated (would allow code to run on the actor from outside) (SRC: src-18 §21:37).
- The operation that creates detached tasks takes a `@Sendable` function (SRC: src-18 §22:05).
- You mark a declaration with the main actor attribute to say it must be executed on the main actor; calling it from outside requires `await` (SRC: src-18 §25:41).
- Types can be placed on the main actor, which makes all members and subclasses be on the main actor; individual methods can opt out via `nonisolated` (SRC: src-18 §26:20).
- Recommendation: use the main actor for UI-facing types/operations and introduce your own actors for managing other program state (SRC: src-18 §26:43).

## Code examples

```swift
// From src-18 §06:00
actor Counter {
    var value = 0
    func increment() -> Int {
        value = value + 1
        return value
    }
}
```

```swift
// From src-18 §07:41
await counter.increment()
```

```swift
// From src-18 §08:05
extension Counter {
    func resetSlowly(to newValue: Int) {
        value = 0
        for _ in 0..<newValue {
            increment()
        }
        assert(value == newValue)
    }
}
```

```swift
// From src-18 §09:00 (image downloader actor; reentrancy example)
actor ImageDownloader {
    var cache: [URL: Image] = [:]

    func image(from url: URL) async throws -> Image? {
        if let cached = cache[url] { return cached }

        let image = try await downloadImage(from: url)

        // Check assumptions after the await
        cache[url] = cache[url, default: image]
        return cache[url]
    }
}
```

```swift
// From src-18 §13:36 (static, non-isolated equality on an actor)
extension LibraryAccount: Equatable {
    static func ==(lhs: LibraryAccount, rhs: LibraryAccount) -> Bool {
        lhs.idNumber == rhs.idNumber
    }
}
```

```swift
// From src-18 §14:41 (nonisolated to satisfy a synchronous protocol requirement)
extension LibraryAccount: Hashable {
    nonisolated func hash(into hasher: inout Hasher) {
        hasher.combine(idNumber)
    }
}
```

```swift
// From src-18 §16:25 (detached task — closure not isolated to the actor)
func readLater() {
    Task.detached {
        await read()
    }
}
```

```swift
// From src-18 §20:22 (Sendable struct)
struct Book: Sendable {
    var title: String
    var authors: [Author]
}
```

```swift
// From src-18 §20:43 (conditional Sendable conformance)
struct Pair<T, U> {
    var first: T
    var second: U
}

extension Pair: Sendable where T: Sendable, U: Sendable { }
```

```swift
// From src-18 §25:41 (main actor attribute on a method)
@MainActor func checkedOut(_ books: [Book]) { /* update UI */ }

await checkedOut(booksOnLoan)
```

## Caveats and pitfalls

- "Data races are notoriously hard to avoid and debug."
  (SRC: src-18 §01:18)
- Synchronization primitives "require careful discipline to use exactly correctly, every single time, or we'll end up with a data race."
  (SRC: src-18 §04:33)
- "It is important to ensure that you haven't made assumptions about that state prior to the await that may not hold after the await."
  (SRC: src-18 §10:09)
- "And remember that await is a potential suspension point. If your code gets suspended, the program and world will move on before your code gets resumed. Any assumptions you've made about global state, clocks, timers, or your actor will need to be checked after the await."
  (SRC: src-18 §12:38)
- "Because nonisolated methods are treated as being outside the actor, they cannot reference mutable state on the actor."
  (SRC: src-18 §15:02)
- A reference into the mutable state of the actor (e.g. returning a class instance) shared outside the actor "creates the potential for data races."
  (SRC: src-18 §17:58)
- "Value types and actors are both safe to use concurrently, but classes can still pose problems."
  (SRC: src-18 §18:25)
- Sendable enforcement: "it will become an error to pass a non-Sendable type across actor boundaries."
  (SRC: src-18 §19:55)
- "If you do too much work on the main thread… your UI will freeze."
  (SRC: src-18 §23:55)

## Related claims worth verifying

- Source mentions a better solution to avoid redundant downloads is included in the code associated with the video, but does not show it in the talk (SRC: src-18 §12:00). Likely needs another source.
- Source notes that Swift "will eventually start checking" Sendable statically but does not specify the language version (SRC: src-18 §19:55). Likely needs another source for the version timeline.
- Source points to a session on updating an app for Swift concurrency and a "Behind the scenes" session for implementation details (SRC: src-18 §27:53). Likely needs another source for those topics.
