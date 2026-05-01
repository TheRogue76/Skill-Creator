---
id: src-25
url: https://developer.apple.com/videos/play/wwdc2025/268/
title: Embracing Swift concurrency
author: Apple — Doug Gregor
accessed: 2026-05-01
type: video
status: complete
transcript_url: https://developer.apple.com/videos/play/wwdc2025/268/
---

## Key concepts

> "Concurrency allows code to perform multiple tasks at the same time."
> (SRC: src-25 §00:15)

> "Swift's concurrency model is designed to make concurrent code easier to write correctly."
> (SRC: src-25 §00:36)

> "The main thread and all of its data is represented by the main actor."
> (SRC: src-25 §03:44)

> "We say that such code is isolated to the main actor."
> (SRC: src-25 §04:09)

> "A task executes independently of other code, and should be created to perform a specific operation end-to-end."
> (SRC: src-25 §07:31)

> "A single thread alternating between multiple tasks is called 'interleaving'."
> (SRC: src-25 §08:28)

> "We refer to types that are always safe to share concurrently as Sendable types."
> (SRC: src-25 §16:52)

> "Sendable is a protocol, and any type that conforms to Sendable is safe to share."
> (SRC: src-25 §16:57)

> "An actor type is similar to a main-actor class."
> (SRC: src-25 §24:55)

- The `@MainActor` notation specifies that data or code is on the main actor (SRC: src-25 §03:54).
- `@concurrent` tells Swift to run the function in the background (SRC: src-25 §11:16).
- An `@concurrent` function will always switch off of an actor to run (SRC: src-25 §13:09).
- The `nonisolated` keyword separates code from any actor; if called from the main actor it stays on the main actor, if called from a background thread it stays on a background thread (SRC: src-25 §12:18).
- The concurrent thread pool contains all of the system's background threads (SRC: src-25 §14:20).

## Behaviors and patterns

- Swift makes the introduction of concurrency explicit and identifies what data is shared across concurrent tasks, leveraging this to identify potential data races at compile time (SRC: src-25 §00:42).
- Many apps only need to use concurrency sparingly, and some don't need concurrency at all; concurrent code is more complex than single-threaded code, and you should only introduce concurrency as you need it (SRC: src-25 §01:03).
- Apps should start by running all of their code on the main thread; you can get really far with single-threaded code (SRC: src-25 §01:17).
- The recommended progression: single-threaded → asynchronous tasks for high-latency operations → concurrency to move work to background threads → actors to move data off the main thread (SRC: src-25 §02:50).
- When you run a program, code starts on the main thread and stays there until you explicitly introduce concurrency (SRC: src-25 §03:20).
- There is no concurrency on the main actor because there is only one main thread that can run it (SRC: src-25 §03:49).
- Swift ensures main-actor code only ever runs on the main thread, and main-actor data is only ever accessed from there (SRC: src-25 §04:01).
- Main actor by default mode is like the Swift compiler writing `@MainActor` for you on everything in that module, letting you freely access shared state like static variables (SRC: src-25 §04:18).
- Protecting code with the main actor by default is driven by a build setting; use this primarily for your main app module and any modules focused on UI interactions (SRC: src-25 §04:36).
- Main actor mode is enabled by default for new app projects created with Xcode 26 (SRC: src-25 §04:47).
- `await` indicates where the function might suspend, meaning it stops running on the current thread until the event it's waiting for happens, then resumes (SRC: src-25 §06:27).
- Many library APIs like URLSession will offload work to the background for you, so adopting async/await alone (without introducing your own concurrency) can improve responsiveness (SRC: src-25 §06:58).
- An async function runs in a task; tasks are commonly created in response to events such as a button press (SRC: src-25 §07:28).
- Tasks are independent from each other; each task can take turns on the main thread, with the main thread running pieces of each task as they become ready (SRC: src-25 §08:17).
- Use multiple tasks for independent operations; use a single task when work must run in a specific order (SRC: src-25 §09:06).
- If your app isn't responsive, use a profiling tool such as Instruments to determine where time is being spent; if work can't be made faster without concurrency, you may need concurrency (SRC: src-25 §10:11).
- Concurrency lets parts of your code run on a background thread in parallel with the main thread so it doesn't block the UI, and can use more CPU cores (SRC: src-25 §10:27).
- Three strategies for breaking ties to the main actor when adopting `@concurrent`: move main-actor code into a caller that runs on the main actor; use `await` to access the main actor asynchronously; or add `nonisolated` if the code doesn't need to be on the main actor at all (SRC: src-25 §11:53).
- Checking a cache before making any async calls is good for eliminating latency: if cached, the function completes synchronously without suspending (SRC: src-25 §12:38).
- For libraries, it's best to provide a nonisolated API and let clients decide whether to offload work; nonisolated code is flexible because it stays on whatever caller it was called on (SRC: src-25 §13:47).
- The system schedules work on the concurrent thread pool; smaller devices like a watch may have only one or two threads, larger systems have more (SRC: src-25 §14:27).
- A task that suspends and resumes may resume on a different thread in the concurrent pool (SRC: src-25 §14:43).
- Value types (URL, strings, integers, dates, dictionaries, arrays of value types, structs/enums of value types) are Sendable because each copy is independent (SRC: src-25 §15:56).
- Collections like Array define conditional Sendable conformances (Sendable when their elements are) (SRC: src-25 §17:03).
- Structs and enums can be marked Sendable when all their instance data is Sendable (SRC: src-25 §17:10).
- Main actor types are implicitly Sendable (SRC: src-25 §17:16).
- Actors protect non-Sendable state by ensuring it's only accessed by one task at a time; the compiler checks values sent into or out of an actor are Sendable (SRC: src-25 §17:22).
- A reference to a main-actor-isolated class is safe to pass to a background thread because the main actor protects the mutable state (SRC: src-25 §18:07).
- A newly-created object that isn't referenced by any concurrent code is safe to send to another actor (SRC: src-25 §19:04).
- Swift produces compiler errors when code tries to share a non-Sendable type concurrently, preventing data races (SRC: src-25 §20:08).
- To avoid concurrent modification, perform all mutations on a non-Sendable object before sending it to another actor (SRC: src-25 §21:16).
- Model classes used with the UI should likely start on the main actor; if they later need background work, make them `nonisolated` but probably not Sendable (SRC: src-25 §21:27).
- Keeping model classes non-Sendable prevents concurrent modification; making a class Sendable usually requires low-level synchronization like a lock (SRC: src-25 §21:53).
- Closures can capture shared state; only make a function type Sendable if you need to share it concurrently (SRC: src-25 §22:06).
- When too much state lives on the main actor causing tasks to "check in" with the main thread frequently, introduce actors to move that state off the main thread (SRC: src-25 §23:24).
- Actor types isolate their data so only one thread touches data at a time, are Sendable so you can freely share actor objects, and unlike the main actor there can be many independent actor objects not tied to a single thread (SRC: src-25 §24:59).
- Use actors when storing data on the main actor causes too much code to run on the main thread; separate one non-UI subsystem (e.g., network management) into a new actor (SRC: src-25 §25:34).
- Most classes in an app are not meant to be actors: UI-facing classes stay on the main actor; model classes are generally on the main actor or kept non-Sendable (SRC: src-25 §25:50).
- Recommended build settings: enable Approachable Concurrency for all projects; for UI-interacting modules also set default actor isolation to 'main actor' (SRC: src-25 §26:48).
- The Approachable Concurrency setting enables a suite of upcoming features that make it easier to work with concurrency (SRC: src-25 §26:53).
- Setting default actor isolation to 'main actor' puts code on the main actor unless you've said otherwise (SRC: src-25 §27:09).
- These settings work together to make single-threaded apps easier to write and provide a more approachable path to introducing concurrency (SRC: src-25 §27:18).

## Code examples

```swift
// From src-25 §11:11
// Applying @concurrent to offload work to the background
@concurrent
func decodeImage(...) { ... }
```

```swift
// From src-25 §12:32 — moving main-actor work into a caller, awaiting concurrent work
// fetchAndDisplayImage runs on the main actor; checks cache before any async call;
// awaits decodeImage (a @concurrent function) for the offloaded work.
func fetchAndDisplayImage() async {
    // check cache on main actor
    // if cached, return synchronously
    let image = await decodeImage(data)
    // display on main actor
}
```

## Caveats and pitfalls

- "Sharing mutable state in concurrent code is notoriously prone to mistakes that lead to hard-to-fix runtime bugs."
  (SRC: src-25 §15:03)
- "If you change something about the object through one variable, such as scaling the image, then those changes are immediately visible through the other variables that point at the same object." — concurrent modification of a shared class can cause data races, UI glitches, or crashes (SRC: src-25 §18:43).
- A data race occurs when one thread mutates an image's width/height/pixels while another iterates over the old dimensions, leading to a crash from out-of-bounds access (SRC: src-25 §19:42).
- After sending an object to the main actor, trying to change it elsewhere produces a compiler error about unsafe concurrent access (SRC: src-25 §21:12).
- Excessive state on the main actor creates contention: many tasks hopping to the main thread can add up to UI glitches even if individual operations are quick (SRC: src-25 §24:15).
- For library authors, `@concurrent` isn't always the best choice because how long work takes depends on input size; small inputs may be fine on the main thread (SRC: src-25 §13:29).

## Related claims worth verifying

- Reference to companion talk "Beyond the basics of structured concurrency" for additional ways to introduce concurrency (SRC: src-25 §13:20). Likely needs another source.
- The Swift 6 migration guide is referenced for more questions about concurrency and the road to data-race safety (SRC: src-25 §27:37). Likely needs another source.
- A code-along companion talk shows the concepts applied in an example app (SRC: src-25 §27:44). Likely needs another source.
