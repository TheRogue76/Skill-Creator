---
id: src-37
url: https://www.donnywals.com/should-you-opt-in-to-swift-6-2s-main-actor-isolation/
title: Should you opt-in to Swift 6.2's Main Actor isolation?
author: Donny Wals
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "Global actor isolation is set to `MainActor.self`"
> (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26)

> "Approachable concurrency is enabled"
> (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26)

- New Xcode 26 projects enable two new features by default: global actor isolation set to `MainActor.self`, and Approachable Concurrency (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26).
- The global actor isolation setting automatically isolates all your code to either the Main Actor or no actor at all; `nil` and `MainActor.self` are the only two valid values (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26).
- All code written in a project created with Xcode 26 will be isolated to the main actor unless it's isolated to another actor or marked `nonisolated` (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26).
- Actors and their members are not `@MainActor` isolated under the default (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26).

## Behaviors and patterns

- With Main Actor by default, your app will effectively be single threaded unless you explicitly introduce concurrency; everything starts on the main thread and stays there unless you decide to leave the Main Actor (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26).
- For SPM Packages, a newly created package does not have its `defaultIsolation` flag set, so a new SPM Package will not isolate code to the MainActor by default (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages).
- You can change SPM default isolation by passing `defaultIsolation` to your target's `swiftSettings` (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages).
- A newly created SPM Package also won't have Approachable Concurrency turned on, and won't have `NonIsolatedNonSendingByDefault` turned on by default (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages).
- In your app target, everything runs on the Main Actor by default; `nonisolated` `async` functions defined in the app target run on the caller's actor by default — called from the main actor they run on the Main Actor; called from elsewhere they run there (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages).
- In SPM Packages (without the new flags), the default is for code to not run on the Main Actor by default, and `nonisolated` `async` functions run on a background thread no matter what (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages).
- A heavy-concurrency codebase has a lot of data race potential, so Swift flags many potential issues even when you didn't intend to introduce concurrency; Swift 6.2 is better at recognizing safe-but-concurrent code, but as a general rule you should manage concurrency carefully and avoid introducing it by default (SRC: src-37 §The rationale for running code on the Main Actor by default).
- The error "sending self.movieRepository risks causing data races" arises when a `nonisolated` `async` method is called on a Main-Actor-isolated instance: inside the function `self` would be accessed from a background thread while the view also accesses it on the main actor, creating a possible data race (SRC: src-37 §The rationale for running code on the Main Actor by default).
- Two ways to fix the sending-self error: (1) make sure the function runs on the same actor as its callsite (what `nonisolated(nonsending)` would achieve), or (2) make sure the function runs on the Main Actor (SRC: src-37 §The rationale for running code on the Main Actor by default).
- Annotating individual methods `@MainActor` can simply move the compiler error elsewhere when those methods internally call non-Main-Actor-isolated functions on a non-`Sendable`/non-isolated object (SRC: src-37 §The rationale for running code on the Main Actor by default).
- A specific fix can be to mark the type as `Sendable`; if mutable state prevents that, isolating the entire type to the Main Actor lets you safely pass `self` around while still keeping a `decode` function as `nonisolated` and `async` to keep it off the Main Actor (SRC: src-37 §The rationale for running code on the Main Actor by default).
- Pre-Swift 6.2 default was to introduce concurrency by default ("run as much as possible in parallel"); the author argues this is almost never true and concurrency is not the best default (SRC: src-37 §The problem with the above...).
- Pre-Swift Concurrency, most functions ran wherever they were called from, so a lot of code ran on the main thread; if you needed concurrency you introduced it explicitly (SRC: src-37 §The problem with the above...).
- The new Xcode 26 default returns this behavior by running code on the main actor by default and by having `nonisolated` `async` functions inherit the caller's actor by default (SRC: src-37 §The problem with the above...).
- With default Main Actor isolation + Approachable Concurrency, you no longer need to annotate individual `async` methods with `@MainActor`; instead, you mark the function that should run off the Main Actor with `@concurrent` (SRC: src-37 §Understanding how default isolation simplifies our code).
- Marking `decode` as `@concurrent` ensures it is not Main-Actor isolated and always runs on a background thread (SRC: src-37 §Understanding how default isolation simplifies our code).
- Both `async` and plain functions in a Main-Actor-isolated repository run on the Main Actor; this is fine because once you hit `await`, the `async` function suspends so the Main Actor can do other work until the awaited function returns (SRC: src-37 §Understanding how default isolation simplifies our code).
- Concurrency does not always increase performance; thread hopping (running on one thread, hopping to another, then back) carries a small cost (SRC: src-37 §Performance impact of Main Actor by default).
- It's often cheaper for a quick operation that started on the Main Actor to stay there than to run it on a background thread and hand the result back (SRC: src-37 §Performance impact of Main Actor by default).
- Being on the Main Actor by default makes leaving the Main Actor more explicit, helping you decide whether you're ready to pay the thread-hop cost (SRC: src-37 §Performance impact of Main Actor by default).
- For app targets, running on the Main Actor by default makes a ton of sense: simpler code and concurrency only when needed (SRC: src-37 §So, should you set your default isolation to the Main Actor?).
- Mark objects as `nonisolated` when they need to be used from multiple actors without awaiting each interaction; models are a good example (SRC: src-37 §So, should you set your default isolation to the Main Actor?).
- Use `@concurrent` to ensure certain `async` functions don't run on the Main Actor; use `nonisolated` on functions that should inherit the caller's actor (SRC: src-37 §So, should you set your default isolation to the Main Actor?).
- The author's typical practice: use either `@concurrent` or nothing (`@MainActor` by default); needing `nonisolated` is more rare in his experience (SRC: src-37 §So, should you set your default isolation to the Main Actor?).
- For SPM Packages the decision is less obvious: a `Networking` package probably should not use the main actor by default — instead make everything `Sendable`, or design the `Networking` object as an `actor` (SRC: src-37 §So, should you set your default isolation to the Main Actor?).
- For UI Packages, you probably do want to isolate to the Main Actor by default since pretty much everything in a UI Package should be used from the Main Actor anyway (SRC: src-37 §So, should you set your default isolation to the Main Actor?).
- Author's overall recommendation: when in doubt, isolating to the Main Actor is a good default; switch specific code to `@concurrent` when it needs to run on a background thread (SRC: src-37 §So, should you set your default isolation to the Main Actor?).

## Code examples

```swift
// From src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26
// this class is @MainActor isolated by default
class MyClass {
    // this property is @MainActor isolated by default
    var counter = 0

    func performWork() async {
        // this function is @MainActor isolated by default
    }

    nonisolated func performOtherWork() async {
        // this function is nonisolated so it's not @MainActor isolated
    }
}

// this actor and its members won't be @MainActor isolated
actor Counter {
    var count = 0
}
```

```swift
// From src-37 §Understanding how Main Actor isolation is applied for new SPM Packages
swiftSettings: [
    .defaultIsolation(MainActor.self)
]
```

```swift
// From src-37 §The rationale for running code on the Main Actor by default
struct MoviesList: View {
    @State var movieRepository = MovieRepository()
    @State var movies = [Movie]()

    var body: some View {
        Group {
            if movies.isEmpty == false {
                List(movies) { movie in
                    Text(movie.id.uuidString)
                }
            } else {
                ProgressView()
            }
        }.task {
            do {
                // Sending 'self.movieRepository' risks causing data races
                movies = try await movieRepository.loadMovies()
            } catch {
                movies = []
            }
        }
    }
}
```

```swift
// From src-37 §The rationale for running code on the Main Actor by default
class MovieRepository {
    @MainActor
    func loadMovies() async throws -> [Movie] {
        let req = makeRequest()
        let movies: [Movie] = try await perform(req)
        return movies
    }

    func makeRequest() -> URLRequest {
        let url = URL(string: "https://example.com")!
        return URLRequest(url: url)
    }

    @MainActor
    func perform<T: Decodable>(_ request: URLRequest) async throws -> T {
        let (data, _) = try await URLSession.shared.data(for: request)
        // Sending 'self' risks causing data races
        return try await decode(data)
    }

    nonisolated func decode<T: Decodable>(_ data: Data) async throws -> T {
        return try JSONDecoder().decode(T.self, from: data)
    }
}
```

```swift
// From src-37 §Understanding how default isolation simplifies our code
class MovieRepository {
    func loadMovies() async throws -> [Movie] {
        let req = makeRequest()
        let movies: [Movie] = try await perform(req)
        return movies
    }

    func makeRequest() -> URLRequest {
        let url = URL(string: "https://example.com")!
        return URLRequest(url: url)
    }

    func perform<T: Decodable>(_ request: URLRequest) async throws -> T {
        let (data, _) = try await URLSession.shared.data(for: request)
        return try await decode(data)
    }

    @concurrent func decode<T: Decodable>(_ data: Data) async throws -> T {
        return try JSONDecoder().decode(T.self, from: data)
    }
}
```

## Caveats and pitfalls

- "Concurrency is not the best default to have."
  (SRC: src-37 §The problem with the above...)
- "Finding the solution to the issues I describe above is pretty tedious, and it forces us to explicitly opt-out of concurrency for specific methods and eventually an entire class. This feels wrong. It feels like we're having to decrease the quality of our code just to make the compiler happy."
  (SRC: src-37 §The problem with the above...)
- "While running code concurrently can increase performance, concurrency doesn't always increase performance. Additionally, while blocking the main thread is bad we shouldn't be afraid to run code on the main thread."
  (SRC: src-37 §Performance impact of Main Actor by default)
- "Whenever a program runs code on one thread, then hops to another, and then back again, there's a performance cost to be paid. It's a small cost usually, but it's a cost either way."
  (SRC: src-37 §Performance impact of Main Actor by default)
- Annotating individual `async` methods with `@MainActor` can just push the data-race compile error from the view down into the repository because newly Main-Actor-isolated methods may internally call non-Main-Actor-isolated functions on non-`Sendable`/non-isolated objects (SRC: src-37 §The rationale for running code on the Main Actor by default).
- App-target vs SPM-Package defaults differ — app target: code on Main Actor and `nonisolated async` inherits caller's actor; SPM Package (defaults): code not on Main Actor and `nonisolated async` runs on a background thread regardless of caller; the author calls this confusing (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages).
- For a `Networking` SPM Package you probably do not want Main Actor by default — prefer making everything `Sendable` or designing the type as an `actor` (SRC: src-37 §So, should you set your default isolation to the Main Actor?).

## Related claims worth verifying

- `nonisolated(nonsending)` is referenced as the way to make a function run on the same actor as its callsite, but is not defined in detail (SRC: src-37 §The rationale for running code on the Main Actor by default). Likely needs another source.
- `NonIsolatedNonSendingByDefault` is mentioned as an SPM-Package-related flag but not explained (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages). Likely needs another source.
- "Approachable Concurrency" is referenced and linked to a separate post but not defined here (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26). Likely needs another source.
- `@concurrent` is used as the off-Main-Actor opt-out but its full semantics are not enumerated (SRC: src-37 §Understanding how default isolation simplifies our code). Likely needs another source.
