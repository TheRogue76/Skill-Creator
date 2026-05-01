---
id: src-43
url: https://www.hackingwithswift.com/articles/277/whats-new-in-swift-6-2
title: What's new in Swift 6.2?
author: Paul Hudson
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "SE-0466 introduces the ability for code to opt into running on a single actor by default – to effectively go back to being a single-threaded program, where most code runs on the main actor until you say otherwise."
> (SRC: src-43 §Control default actor isolation inference)

> "The new behavior introduced by SE-0461 means that nonisolated async functions will now run on the same actor as their caller unless you say otherwise."
> (SRC: src-43 §Run nonisolated async functions on the caller's actor by default)

> "SE-0472 introduces a new way to create tasks so they start immediately if possible, rather than the existing behavior that only allows tasks to be queued to run at the next opportunity."
> (SRC: src-43 §Starting tasks synchronously from caller context)

> "SE-0371 introduces the ability to mark the deinitializers of actor-isolated classes as being isolated, which allows them to safely access data elsewhere in the class."
> (SRC: src-43 §Isolated synchronous deinit)

> "SE-0470 resolves a small but important concurrency problem by making it possible to restrict a protocol conformance to a specific global actor."
> (SRC: src-43 §Global-actor isolated conformances)

- SE-0469 introduces task naming: tasks and child tasks can be given an optional `name` string for debugging (SRC: src-43 §Task Naming).
- SE-0462 introduces APIs for tasks to detect when their priority has been escalated, and to manually escalate task priority (SRC: src-43 §Task Priority Escalation APIs).
- SE-0475 creates a new `Observations` struct that produces an `AsyncSequence` emitting new values whenever any `@Observable` data changes (SRC: src-43 §Transactional Observation of Values).

## Behaviors and patterns

### Default actor isolation inference (SE-0466)

- To enable default actor isolation, add `-default-isolation MainActor` to compiler flags; types and functions then behave as if annotated with `@MainActor` unless stated otherwise (SRC: src-43 §Control default actor isolation inference).
- The configuration is applied on a per-module basis; external modules can still run on other actors, allowing UI-focused modules to switch to main actor while background-focused modules operate as before (SRC: src-43 §Control default actor isolation inference).
- Networking such as `URLSession.shared.data(from:)` will still run on its own task rather than blocking caller code even when default isolation is MainActor (SRC: src-43 §Control default actor isolation inference).
- This change is part of the larger "Improving the approachability of data-race safety" vision document, not an isolated change (SRC: src-43 §Control default actor isolation inference).
- A separate proposal SE-0478 (under discussion, broadly negative feedback) would allow declaring default actor isolation per-file using syntax like `private typealias DefaultIsolation = MainActor` (SRC: src-43 §Control default actor isolation inference).

### Nonisolated async on caller's actor (SE-0461)

- Before Swift 6.2, a nonisolated async function called from a `@MainActor`-isolated method would not run on the main actor (SRC: src-43 §Run nonisolated async functions on the caller's actor by default).
- From Swift 6.2 onwards, the same nonisolated async function called from a main-actor-isolated method runs on the main actor (SRC: src-43 §Run nonisolated async functions on the caller's actor by default).
- The old behavior was set by SE-0338 (Swift 5.7), which stated async functions not isolated to a particular actor "do not run on any actor's executor" (SRC: src-43 §Run nonisolated async functions on the caller's actor by default).
- To restore the old behavior (switch away from caller's actor automatically), mark the function with the new `@concurrent` attribute, e.g. `@concurrent func fetchLatest()…` (SRC: src-43 §Run nonisolated async functions on the caller's actor by default).

### Immediate tasks (SE-0472)

- `Task.immediate { ... }` creates an unstructured task that starts executing immediately if it's already on the target executor (SRC: src-43 §Starting tasks synchronously from caller context).
- A regular `Task { ... }` doesn't use `await` (no suspension point) but doesn't run immediately either; it is queued to run at the next available opportunity (SRC: src-43 §Starting tasks synchronously from caller context).
- An immediate task runs straight away until its first suspension point, after which it can use `await` and suspend like a regular task (SRC: src-43 §Starting tasks synchronously from caller context).
- Both `Task` and `Task.immediate` are unstructured tasks; task groups also support immediate child tasks via `addImmediateTask()` and `addImmediateTaskUnlessCancelled()` (SRC: src-43 §Starting tasks synchronously from caller context).
- Execution order of `print("Starting")`, then `Task { print("In Task") }`, then `Task.immediate { print("In Immediate Task") }`, then `print("Done")` is: Starting, In Immediate Task, Done, In Task (SRC: src-43 §Starting tasks synchronously from caller context).

### Isolated synchronous deinit (SE-0371)

- Marking `deinit` with the `isolated` keyword on an actor-isolated class causes the deinitializer to move to the actor's executor before running (SRC: src-43 §Isolated synchronous deinit).
- Without `isolated`, the deinitializer of a `@MainActor`-annotated class is not isolated to the main actor — that's just not how global actors work (SRC: src-43 §Isolated synchronous deinit).
- `isolated deinit` is useful when the deinitializer needs to access non-`Sendable` state belonging to the class (SRC: src-43 §Isolated synchronous deinit).

### Global-actor isolated conformances (SE-0470)

- A type can now conform to a protocol only when used on a specific global actor, e.g. `class User: @MainActor Equatable` (SRC: src-43 §Global-actor isolated conformances).
- Without `@MainActor` on the protocol conformance, Swift would be free to run the `==` method on any task including in the background, which is disallowed for a `@MainActor` type, and the code would not build (SRC: src-43 §Global-actor isolated conformances).

### Task naming (SE-0469)

- `Task.init()` and `Task.detached()` now accept an optional `name` parameter; `addTask()` and `addTaskUnlessCancelled()` for task groups also accept a name (SRC: src-43 §Task Naming).
- Names can be hard-coded strings or use string interpolation (SRC: src-43 §Task Naming).
- `Task.name` returns the current task's optional name (SRC: src-43 §Task Naming).

### Task priority escalation (SE-0462)

- Use `withTaskPriorityEscalationHandler { ... } onPriorityEscalated: { oldPriority, newPriority in ... }` to observe escalation events (SRC: src-43 §Task Priority Escalation APIs).
- Manually escalate another task's priority via `task.escalatePriority(to: .high)` (SRC: src-43 §Task Priority Escalation APIs).
- Because there are several priority levels, the `onPriorityEscalated` callback can be triggered multiple times; task priority can only be raised, never lowered (SRC: src-43 §Task Priority Escalation APIs).
- Priority escalation usually happens automatically — e.g. when a high-priority task waits on a low-priority task — and Swift will automatically raise the lower task's priority (SRC: src-43 §Task Priority Escalation APIs).

### Transactional observation (SE-0475)

- `Observations { player1.score }` returns an `Observations<Int, Never>` (an `AsyncSequence`) that emits the value on changes (SRC: src-43 §Transactional Observation of Values).
- Behavior notes: emits the initial value as well as future values; multiple changes in the same instant may be coalesced into a single emission; the sequence can run forever (handle on a separate task); to end iteration, make the observed value optional and set it to nil (SRC: src-43 §Transactional Observation of Values).

### weak let (SE-0481)

- `weak let` declares a weak property that cannot be reassigned after creation but can still be destroyed if its referent is deallocated (SRC: src-43 §weak let).
- `weak let` allows a class to conform to `Sendable`, which `weak var` does not permit (SRC: src-43 §weak let).

## Code examples

```swift
// From src-43 §Control default actor isolation inference
@MainActor
class DataController {
    func load() { }
    func save() { }
}

struct App {
    let controller = DataController()

    init() {
        controller.load()
    }
}
```

```swift
// From src-43 §Run nonisolated async functions on the caller's actor by default
struct Measurements {
    func fetchLatest() async throws -> [Double] {
        let url = URL(string: "https://hws.dev/readings.json")!
        let (data, _) = try await URLSession.shared.data(from: url)
        return try JSONDecoder().decode([Double].self, from: data)
    }
}

@MainActor
struct WeatherStation {
    let measurements = Measurements()

    func getAverageTemperature() async throws -> Double {
        let readings = try await measurements.fetchLatest()
        let average = readings.reduce(0, +) / Double(readings.count)
        return average
    }
}

let station = WeatherStation()
try await print(station.getAverageTemperature())
```

```swift
// From src-43 §Starting tasks synchronously from caller context
print("Starting")

Task {
    print("In Task")
}

Task.immediate {
    print("In Immediate Task")
}

print("Done")
try await Task.sleep(for: .seconds(0.1))
```

```swift
// From src-43 §Isolated synchronous deinit
@MainActor
class DataController {
    func cleanUp() {
        // free up memory
    }

    isolated deinit {
        cleanUp()
    }
}
```

```swift
// From src-43 §Isolated synchronous deinit
@MainActor
class Session {
    let user: User

    init(user: User) {
        self.user = user
        user.isLoggedIn = true
    }

    isolated deinit {
        user.isLoggedIn = false
    }
}
```

```swift
// From src-43 §Global-actor isolated conformances
@MainActor
class User: @MainActor Equatable {
    var id: UUID
    var name: String

    init(name: String) {
        self.id = UUID()
        self.name = name
    }

    static func ==(lhs: User, rhs: User) -> Bool {
        lhs.id == rhs.id
    }
}
```

```swift
// From src-43 §Task Priority Escalation APIs
let newsFetcher = Task(priority: .medium) {
    try await withTaskPriorityEscalationHandler {
        let url = URL(string: "https://hws.dev/messages.json")!
        let (data, _) = try await URLSession.shared.data(from: url)
        return data
    } onPriorityEscalated: { oldPriority, newPriority in
        print("Priority has been escalated to \(newPriority)")
    }
}

newsFetcher.escalatePriority(to: .high)
```

```swift
// From src-43 §Task Naming
let task = Task(name: "MyTask") {
    print("Current task name: \(Task.name ?? "Unknown")")
}
```

```swift
// From src-43 §Task Naming
let stories = await withTaskGroup { group in
    for i in 1...5 {
        group.addTask(name: "Stories \(i)") {
            do {
                let url = URL(string: "https://hws.dev/news-\(i).json")!
                let (data, _) = try await URLSession.shared.data(from: url)
                return try JSONDecoder().decode([NewsStory].self, from: data)
            } catch {
                print("Loading \(Task.name ?? "Unknown") failed.")
                return []
            }
        }
    }

    var allStories = [NewsStory]()

    for await stories in group {
        allStories.append(contentsOf: stories)
    }

    return allStories.sorted { $0.id > $1.id }
}
```

```swift
// From src-43 §weak let
final class User: Sendable {
    let id = UUID()
}

final class Session: Sendable {
    weak let user: User?

    init(user: User?) {
        self.user = user
    }
}
```

## Caveats and pitfalls

- "this new configuration option is applied on a per-module basis, so if you bring in external modules they can still run on other actors" (SRC: src-43 §Control default actor isolation inference).
- "`weak let` means that a property cannot be changed after creation, but it can still be destroyed, so you need to use it carefully" (SRC: src-43 §weak let).
- For global-actor isolated conformances: "if we had tried to conform without using `@MainActor` on the protocol, Swift would be free to run the `==` method on any task, including in the background, which is explicitly disallowed thanks to the whole type being marked `@MainActor`. As a result, our code would not build" (SRC: src-43 §Global-actor isolated conformances).
- For isolated deinit: "Without that `isolated` keyword in there, the deinitializer wouldn't be isolated to the main actor – that's just not how global actors work" (SRC: src-43 §Isolated synchronous deinit).
- For Observations: "The `AsyncSequence` of values being emitted can potentially run forever, so you should put it on a separate task or otherwise handle it carefully" (SRC: src-43 §Transactional Observation of Values).
- "task priority can only ever be raised, never lowered" (SRC: src-43 §Task Priority Escalation APIs).
- "Although this API gives us extra control, it's still best to let priority escalation happen automatically where possible" (SRC: src-43 §Task Priority Escalation APIs).

## Related claims worth verifying

- Source mentions the `@concurrent` attribute as the way to opt back into the old "switch away from caller's actor" behavior under SE-0461 but does not fully define `@concurrent` semantics or syntax (SRC: src-43 §Run nonisolated async functions on the caller's actor by default). Likely needs another source.
- Source references the "Improving the approachability of data-race safety" vision document as the umbrella for these concurrency changes but does not describe its full contents (SRC: src-43 §Control default actor isolation inference). Likely needs another source.
- Source references SE-0338 (Swift 5.7) for the prior nonisolated-async behavior but does not detail it (SRC: src-43 §Run nonisolated async functions on the caller's actor by default). Likely needs another source.
- Source mentions `nonisolated(nonsending)` is not present by name; the article frames the SE-0461 behavior change without that specific spelling (SRC: src-43 §Run nonisolated async functions on the caller's actor by default). Likely needs another source.
- Source mentions SE-0463 changes Objective-C imports so completion handler parameters are considered `@Sendable` unless otherwise requested, but does not give details (SRC: src-43 §And there's more!). Likely needs another source.
