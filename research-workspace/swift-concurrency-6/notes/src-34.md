---
id: src-34
url: https://www.donnywals.com/what-is-concurrent-in-swift-6-2/
title: What is @concurrent in Swift 6.2?
author: Donny Wals
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "A `nonisolated` function is a function that's not isolated to any specific actor. If you're on Swift 6.1, or you're using Swift 6.2 with default settings, that means that a `nonisolated` function will always run on the global executor."
> (SRC: src-34 §Exploring nonisolated functions)

> "Any function that's marked as `nonisolated(nonsending)` will always run on the caller's executor. This unifies behavior for `async` and non-`async` functions"
> (SRC: src-34 §Exploring nonisolated(nonsending) functions)

> "With `@concurrent` we can ensure that a `nonisolated` function runs on the global executor"
> (SRC: src-34 §Offloading work with @concurrent in Swift 6.2)

> "Using `@concurrent` is an explicit declaration to offload work to a background thread. Note that doing so introduces a new isolation domain and will require any state involved to be `Sendable`."
> (SRC: src-34 §Knowing when to use @concurrent)

- Swift 6.2 introduces the `@concurrent` declaration that can be applied to `nonisolated` functions (SRC: src-34 §intro).
- `nonisolated(nonsending)` is the Swift 6.2 feature that motivates the existence of `@concurrent`; without it, `@concurrent` wouldn't exist (SRC: src-34 §intro).

## Behaviors and patterns

- In practical terms, a `nonisolated` function runs its work on a background thread (SRC: src-34 §Exploring nonisolated functions).
- Removing `async` from a `nonisolated` function changes the behavior so that it always runs on the caller's actor instead of the global executor (SRC: src-34 §Exploring nonisolated functions).
- The async/non-async behavior difference for `nonisolated` can be unexpected and confusing, which is why the Swift team added `nonisolated(nonsending)` (SRC: src-34 §Exploring nonisolated functions).
- A `nonisolated(nonsending)` function no longer automatically offloads to the global executor; it runs on the caller's actor (SRC: src-34 §Exploring nonisolated(nonsending) functions).
- `nonisolated(nonsending)` makes code less concurrent and easier to reason about (SRC: src-34 §Exploring nonisolated(nonsending) functions).
- Offloading work to the global executor essentially creates new isolation domains, meaning state passed in or accessed inside the function may be accessed concurrently when there are concurrent calls (SRC: src-34 §Exploring nonisolated(nonsending) functions).
- That concurrent-access requirement forces the involved state to be `Sendable`, which can become a burden over time (SRC: src-34 §Exploring nonisolated(nonsending) functions).
- With `nonisolated(nonsending)`, state passed from the call-site stays in the same isolation context — it isn't moved into a new isolation domain (SRC: src-34 §Exploring nonisolated(nonsending) functions).
- You can make `nonisolated(nonsending)` the default for `nonisolated` functions by opting in to the Swift 6.2 `NonIsolatedNonSendingByDefault` feature flag (SRC: src-34 §Exploring nonisolated(nonsending) functions).
- When the `NonIsolatedNonSendingByDefault` flag is on, every explicitly or implicitly `nonisolated` function is treated as `nonisolated(nonsending)`, so a new mechanism is needed to offload to the global executor — that mechanism is `@concurrent` (SRC: src-34 §Exploring nonisolated(nonsending) functions).
- `@concurrent` makes most sense when you're also using the `NonIsolatedNonSendingByDefault` feature flag; without that flag, plain `nonisolated` still gives the same global-executor behavior (SRC: src-34 §Offloading work with @concurrent in Swift 6.2).
- Marking functions as `@concurrent` can future-proof code and make intent explicit (SRC: src-34 §Offloading work with @concurrent in Swift 6.2).
- `@concurrent` automatically marks the function as `nonisolated`, so you don't need to write `@concurrent nonisolated` (SRC: src-34 §Offloading work with @concurrent in Swift 6.2).
- `@concurrent` can be applied to any function that doesn't have its isolation explicitly set, including a function defined on a `@MainActor` class or a function defined on an `actor` (SRC: src-34 §Offloading work with @concurrent in Swift 6.2).
- `@concurrent` cannot be applied to functions whose isolation is defined explicitly — e.g. combining `@concurrent` with `@MainActor` or with `nonisolated(nonsending)` produces conflicting isolation settings (SRC: src-34 §Offloading work with @concurrent in Swift 6.2).
- In most apps, `@concurrent` should only be introduced when there is a real issue to solve where more concurrency helps (SRC: src-34 §Knowing when to use @concurrent).
- When a function is already `await`ing a network call (e.g. `URLSession.shared.data(from:)`), the suspension already frees the calling actor, so adding `@concurrent` is unnecessary (SRC: src-34 §Knowing when to use @concurrent).
- The recommended pattern is to make the smallest unit of work `@concurrent` (e.g. only the `decode` step) to avoid introducing concurrency where it isn't needed (SRC: src-34 §Knowing when to use @concurrent).
- Concurrency comes with a high complexity cost; less complexity typically means less buggy and more maintainable code (SRC: src-34 §Knowing when to use @concurrent).

## Code examples

```swift
// From src-34 §Exploring nonisolated functions
nonisolated
func decode<T: Decodable>(_ data: Data) async throws -> T {
    // ...
}
```

```swift
// From src-34 §Exploring nonisolated functions
nonisolated
func decode<T: Decodable>(_ data: Data) throws -> T {
    // ...
}
```

```swift
// From src-34 §Exploring nonisolated(nonsending) functions
nonisolated(nonsending)
func decode<T: Decodable>(_ data: Data) async throws -> T {
    // ...
}
```

```swift
// From src-34 §Offloading work with @concurrent in Swift 6.2
@concurrent
func decode<T: Decodable>(_ data: Data) async throws -> T {
    // ...
}
```

```swift
// From src-34 §Offloading work with @concurrent in Swift 6.2
@MainActor
class DataViewModel {
    @concurrent
    func decode<T: Decodable>(_ data: Data) async throws -> T {
        // ...
    }
}
```

```swift
// From src-34 §Offloading work with @concurrent in Swift 6.2
actor DataViewModel {
    @concurrent
    func decode<T: Decodable>(_ data: Data) async throws -> T {
        // ...
    }
}
```

```swift
// From src-34 §Offloading work with @concurrent in Swift 6.2 — INVALID examples
@concurrent @MainActor
func decode<T: Decodable>(_ data: Data) async throws -> T {
    // ...
}

@concurrent nonisolated(nonsending)
func decode<T: Decodable>(_ data: Data) async throws -> T {
    // ...
}
```

```swift
// From src-34 §Knowing when to use @concurrent — case where @concurrent is NOT needed
class Networking {
    func loadData(from url: URL) async throws -> Data {
        let (data, response) = try await URLSession.shared.data(from: url)
        return data
    }
}
```

```swift
// From src-34 §Knowing when to use @concurrent — full default-isolation example
class Networking {
    func getFeed() async throws -> Feed {
        let data = try await loadData(from: Feed.endpoint)
        let feed: Feed = try await decode(data)
        return feed
    }

    func loadData(from url: URL) async throws -> Data {
        let (data, response) = try await URLSession.shared.data(from: url)
        return data
    }

    func decode<T: Decodable>(_ data: Data) async throws -> T {
        let decoder = JSONDecoder()
        return try decoder.decode(T.self, from: data)
    }
}
```

```swift
// From src-34 §Knowing when to use @concurrent — applying @concurrent only to decode
class Networking {
    // ...

    @concurrent
    func decode<T: Decodable>(_ data: Data) async throws -> T {
        let decoder = JSONDecoder()
        return try decoder.decode(T.self, from: data)
    }
}
```

## Caveats and pitfalls

- "You're not allowed to apply `@concurrent` to functions that have their isolation defined explicitly. Both examples below are incorrect since the function would have conflicting isolation settings."
  (SRC: src-34 §Offloading work with @concurrent in Swift 6.2)
- "Using `@concurrent` is an explicit declaration to offload work to a background thread. Note that doing so introduces a new isolation domain and will require any state involved to be `Sendable`. That's not always an easy thing to pull off."
  (SRC: src-34 §Knowing when to use @concurrent)
- "Introducing concurrency with `@concurrent` is not a bad thing but we do want to limit the amount of concurrency in our app. That's because concurrency comes with a pretty high complexity cost"
  (SRC: src-34 §Knowing when to use @concurrent)

## Related claims worth verifying

- The `NonIsolatedNonSendingByDefault` feature flag is mentioned as a Swift 6.2 opt-in but not specified beyond name and effect (SRC: src-34 §Exploring nonisolated(nonsending) functions). Likely needs another source for the proposal/spec details.
