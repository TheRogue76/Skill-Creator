---
id: src-6
url: https://docs.swift.org/swift-book/documentation/the-swift-programming-language/concurrency/
title: Concurrency - The Swift Programming Language
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "*Asynchronous code* can be suspended and resumed later, although only one piece of the program executes at a time."
> (SRC: src-6 §Concurrency)

> "*Parallel code* means multiple pieces of code run simultaneously — for example, a computer with a four-core processor can run four pieces of code at the same time, with each core carrying out one of the tasks."
> (SRC: src-6 §Concurrency)

> "The rest of this chapter uses the term *concurrency* to refer to this common combination of asynchronous and parallel code."
> (SRC: src-6 §Concurrency)

> "A common problem in concurrent code happens when multiple pieces of code try to access some piece of shared mutable state — this is known as a *data race*."
> (SRC: src-6 §Concurrency)

> "An *asynchronous function* or *asynchronous method* is a special kind of function or method that can be suspended while it's partway through execution."
> (SRC: src-6 §Defining and Calling Asynchronous Functions)

> "A *task* is a unit of work that can be run asynchronously as part of your program. All asynchronous code runs as part of some task."
> (SRC: src-6 §Tasks and Task Groups)

> "Because of the explicit relationship between tasks and task groups, this approach is called *structured concurrency*."
> (SRC: src-6 §Tasks and Task Groups)

> "Unlike tasks that are part of a task group, an *unstructured task* doesn't have a parent task. You have complete flexibility to manage unstructured tasks in whatever way your program needs, but you're also completely responsible for their correctness."
> (SRC: src-6 §Unstructured Concurrency)

> "Whenever you read or modify a piece of data, Swift ensures that no other code is modifying it concurrently. This guarantee is called *data isolation*."
> (SRC: src-6 §Isolation)

> "An actor is an object that protects access to mutable data by forcing code to take turns accessing that data."
> (SRC: src-6 §The Main Actor)

> "Like classes, actors are reference types... Unlike classes, actors allow only one task to access their mutable state at a time, which makes it safe for code in multiple tasks to interact with the same instance of an actor."
> (SRC: src-6 §Actors)

> "Swift guarantees that only code running on an actor can access that actor's local state. This guarantee is known as *actor isolation*."
> (SRC: src-6 §Actors)

> "The main actor is a global singleton instance of the MainActor type."
> (SRC: src-6 §Global Actors)

> "Inside of a task or an instance of an actor, the part of a program that contains mutable state, like variables and properties, is called a *concurrency domain*."
> (SRC: src-6 §Sendable Types)

> "A type that can be shared from one concurrency domain to another is known as a *sendable* type."
> (SRC: src-6 §Sendable Types)

- The Swift concurrency model is built on top of threads, but you don't interact with them directly; an asynchronous function can give up the thread it's running on, and Swift makes no guarantee about which thread it resumes on (SRC: src-6 §Concurrency).
- You use actors and isolation to protect against data races; Swift detects and prevents data races, and most produce a compile-time error, while some can only be detected at runtime and terminate execution (SRC: src-6 §Concurrency).

## Behaviors and patterns

### async/await syntax

- To indicate a function is asynchronous, write the `async` keyword in its declaration after its parameters; for a function that returns a value, write `async` before the return arrow `->` (SRC: src-6 §Defining and Calling Asynchronous Functions).
- For a function that's both asynchronous and throwing, write `async` before `throws` (SRC: src-6 §Defining and Calling Asynchronous Functions).
- When calling an asynchronous method, execution suspends until that method returns; you write `await` in front of the call to mark the possible suspension point (SRC: src-6 §Defining and Calling Asynchronous Functions).
- Inside an asynchronous method, the flow of execution can be suspended *only* when you call another asynchronous method — suspension is never implicit or preemptive — so every possible suspension point is marked with `await` (SRC: src-6 §Defining and Calling Asynchronous Functions).
- Marking suspension points with `await` is also called *yielding the thread* because Swift suspends execution on the current thread and runs other code on it (SRC: src-6 §Defining and Calling Asynchronous Functions).
- Asynchronous functions can be called only from: the body of an asynchronous function/method/property; the static `main()` method of a structure/class/enumeration marked `@main`; or an unstructured child task (SRC: src-6 §Defining and Calling Asynchronous Functions).
- `Task.sleep(for:tolerance:clock:)` suspends the current task for at least the given amount of time and is useful for learning how concurrency works (SRC: src-6 §Defining and Calling Asynchronous Functions).
- There's no safe way to wrap asynchronous code so you can call it from synchronous code and wait for the result; the Swift standard library intentionally omits this unsafe functionality (SRC: src-6 §Defining and Calling Asynchronous Functions).
- When adding concurrent code to an existing project, work from the top down — start by converting the top-most layer to use concurrency; there's no bottom-up approach because synchronous code can never call asynchronous code (SRC: src-6 §Defining and Calling Asynchronous Functions).

### Asynchronous sequences

- An asynchronous sequence lets you wait for one element of a collection at a time using `for`-`await`-`in`; the loop potentially suspends at the beginning of each iteration while waiting for the next element (SRC: src-6 §Asynchronous Sequences).
- You can use your own types in `for`-`await`-`in` by adding conformance to the `AsyncSequence` protocol (SRC: src-6 §Asynchronous Sequences).

### Calling asynchronous functions in parallel

- Calling an asynchronous function with `await` runs only one piece of code at a time; the caller waits for that code to finish before moving on (SRC: src-6 §Calling Asynchronous Functions in Parallel).
- To call an asynchronous function and let it run in parallel, write `async` in front of `let` when defining a constant, then write `await` each time you use the constant (SRC: src-6 §Calling Asynchronous Functions in Parallel).
- With `async let`, calls start without waiting for the previous one to complete; if there are enough system resources, they can run at the same time (SRC: src-6 §Calling Asynchronous Functions in Parallel).
- Use `await` when subsequent code depends on the result (sequential work); use `async`-`let` when you don't need the result until later (parallel work); both allow other code to run while suspended (SRC: src-6 §Calling Asynchronous Functions in Parallel).

### Tasks and task groups

- A task does only one thing at a time, but creating multiple tasks lets Swift schedule them to run simultaneously (SRC: src-6 §Tasks and Task Groups).
- The `async`-`let` syntax implicitly creates a child task (SRC: src-6 §Tasks and Task Groups).
- You can create a task group (an instance of `TaskGroup`) and explicitly add child tasks via `group.addTask`, giving more control over priority and cancellation, and allowing a dynamic number of tasks (SRC: src-6 §Tasks and Task Groups).
- Tasks are arranged in a hierarchy: each task in a task group has the same parent task, and each task can have child tasks (SRC: src-6 §Tasks and Task Groups).
- Advantages of structured concurrency: a parent task can't forget to wait for its child tasks to complete; setting higher priority on a child escalates the parent's priority; canceling the parent automatically cancels each child; task-local values propagate to child tasks efficiently and automatically (SRC: src-6 §Tasks and Task Groups).
- If the work in a task group could throw an error, call `withThrowingTaskGroup(of:returning:body:)` instead of `withTaskGroup` (SRC: src-6 §Tasks and Task Groups).
- For a task group that returns a result, accumulate results inside the closure passed to `withTaskGroup(of:returning:body:)` (SRC: src-6 §Tasks and Task Groups).

### Task cancellation

- Swift concurrency uses a cooperative cancellation model: each task checks whether it has been canceled at appropriate points and responds appropriately (SRC: src-6 §Task Cancellation).
- Responding to cancellation usually means: throwing an error like `CancellationError`; returning `nil` or an empty collection; or returning the partially completed work (SRC: src-6 §Task Cancellation).
- A task can detect cancellation by calling the `Task.checkCancellation()` type method (which throws if canceled) or by reading the `Task.isCancelled` type property (which lets you perform clean-up) (SRC: src-6 §Task Cancellation).
- Use `addTaskUnlessCancelled(priority:operation:)` on a task group to avoid starting new work after cancellation; if the group is canceled, the returned `added` value is `false` (SRC: src-6 §Task Cancellation).
- To check whether a task has been canceled from outside that task, use the `isCancelled` instance property instead of the type property (SRC: src-6 §Task Cancellation).
- For work that needs immediate notification of cancellation, use `Task.withTaskCancellationHandler(operation:oncancel:isolation:)`; cancellation remains cooperative — the task either runs to completion or checks for cancellation and stops early (SRC: src-6 §Task Cancellation).

### Unstructured concurrency

- Calling the `Task` initializer creates an unstructured task that defaults to running with the same actor isolation, priority, and task-local state as the current task (SRC: src-6 §Unstructured Concurrency).
- Calling `Task.detached(name:priority:operation:)` creates a *detached task* — more independent from surrounding code; it defaults to running without any actor isolation and doesn't inherit the current task's priority or task-local state (SRC: src-6 §Unstructured Concurrency).
- Both unstructured task creation calls return a task you can interact with — for example, to wait for its result or to cancel it (SRC: src-6 §Unstructured Concurrency).

### Isolation

- Three main ways to isolate data: (1) immutable data is always isolated because constants can't be modified; (2) data referenced only by the current task is always isolated, including closure-captured variables since Swift ensures the closure isn't used concurrently; (3) data protected by an actor is isolated if the code accessing it is also isolated to that actor (SRC: src-6 §Isolation).

### The Main Actor

- In an app, the main actor protects all of the data used to show the UI; it takes turns rendering the UI, handling UI events, and running code that queries or updates the UI (SRC: src-6 §The Main Actor).
- Before you start using concurrency, everything runs on the main actor; you can move long-running or resource-intensive code off the main actor safely (SRC: src-6 §The Main Actor).
- The main actor is closely related to but not the same as the main thread; the main actor has private mutable state, the main thread serializes access to that state — when you run code on the main actor, Swift executes it on the main thread (SRC: src-6 §The Main Actor).
- To ensure a function always runs on the main actor, mark it with the `@MainActor` attribute; from main-actor code you can call it synchronously, but from non-main-actor code you must `await` it because switching to the main actor introduces a potential suspension point (SRC: src-6 §The Main Actor).
- To ensure a closure runs on the main actor, write `@MainActor` before the capture list and before `in` at the start of the closure (SRC: src-6 §The Main Actor).
- You can write `@MainActor` on a structure, class, or enumeration to ensure all methods and property access run on the main actor (SRC: src-6 §The Main Actor).
- When building on a framework whose protocols/base classes are already marked `@MainActor`, conforming/subclassing types are implicitly `@MainActor`; you don't usually write it on your own types (SRC: src-6 §The Main Actor).
- For finer-grained control, write `@MainActor` on individual properties or methods that need to run on the main actor (SRC: src-6 §The Main Actor).
- If a property wrapper's `wrappedValue` is marked `@MainActor`, any property using that wrapper is implicitly marked `@MainActor` (SRC: src-6 §The Main Actor).

### Actors

- Introduce an actor with the `actor` keyword followed by its definition in braces; instances are created with the same initializer syntax as structures and classes (SRC: src-6 §Actors).
- When you access a property or method of an actor from outside, you use `await` to mark the potential suspension point; if another task is already interacting with the logger, this code suspends while waiting (SRC: src-6 §Actors).
- Code that's part of the actor doesn't write `await` when accessing the actor's properties (SRC: src-6 §Actors).
- Actors allow only one task at a time to interact with mutable state, which prevents observers from seeing temporarily inconsistent state during multi-step updates (SRC: src-6 §Actors).
- Code outside the actor that tries to access an actor's properties directly (without `await`) produces a compile-time error (SRC: src-6 §Actors).
- Three guarantees of the Swift concurrency model: code between possible suspension points runs sequentially without interruption from other concurrent code (though other concurrent code can run simultaneously); code that interacts with an actor's local state runs only on that actor; an actor runs only one piece of code at a time (SRC: src-6 §Actors).
- You can move temporarily-inconsistent-state code into a synchronous method, which is guaranteed to never contain potential suspension points; later attempts to introduce a suspension point will produce a compile-time error rather than a bug (SRC: src-6 §Actors).

### Global actors

- A normal actor can have multiple instances each providing independent isolation, which is why isolated data is declared as instance properties; `MainActor` is a singleton, so the type alone identifies the actor and main-actor isolation can be marked using just an attribute (SRC: src-6 §Global Actors).
- You can define your own singleton global actors using the `@globalActor` attribute (SRC: src-6 §Global Actors).

### Sendable types

- Some data can't be shared between concurrency domains because it contains mutable state but doesn't protect against overlapping access (SRC: src-6 §Sendable Types).
- A class with mutable properties that doesn't serialize access can produce unpredictable and incorrect results when passed between tasks (SRC: src-6 §Sendable Types).
- You mark a type as sendable by declaring conformance to the `Sendable` protocol; the protocol has no code requirements but has semantic requirements Swift enforces (SRC: src-6 §Sendable Types).
- Three general ways for a type to be sendable: (1) the type is a value type whose mutable state is made up of other sendable data; (2) the type has no mutable state and its immutable state is made up of other sendable data; (3) the type has code that ensures the safety of its mutable state, like a class marked `@MainActor` or one that serializes access to its properties on a particular thread or queue (SRC: src-6 §Sendable Types).
- A structure with only sendable properties that isn't marked `public` or `@usableFromInline` is implicitly sendable (SRC: src-6 §Sendable Types).
- To explicitly mark a type as not sendable, write an unavailable conformance to `Sendable` (SRC: src-6 §Sendable Types).

## Code examples

```swift
// From src-6 §Defining and Calling Asynchronous Functions
func listPhotos(inGallery name: String) async -> [String] {
    let result = // ... some asynchronous networking code ...
    return result
}
```

```swift
// From src-6 §Defining and Calling Asynchronous Functions
let photoNames = await listPhotos(inGallery: "Summer Vacation")
let sortedNames = photoNames.sorted()
let name = sortedNames[0]
let photo = await downloadPhoto(named: name)
show(photo)
```

```swift
// From src-6 §Defining and Calling Asynchronous Functions
func listPhotos(inGallery name: String) async throws -> [String] {
    try await Task.sleep(for: .seconds(2))
    return ["IMG001", "IMG99", "IMG0404"]
}

let photos = try await listPhotos(inGallery: "A Rainy Weekend")
```

```swift
// From src-6 §Asynchronous Sequences
import Foundation

let handle = FileHandle.standardInput
for try await line in handle.bytes.lines {
    print(line)
}
```

```swift
// From src-6 §Calling Asynchronous Functions in Parallel
async let firstPhoto = downloadPhoto(named: photoNames[0])
async let secondPhoto = downloadPhoto(named: photoNames[1])
async let thirdPhoto = downloadPhoto(named: photoNames[2])

let photos = await [firstPhoto, secondPhoto, thirdPhoto]
show(photos)
```

```swift
// From src-6 §Tasks and Task Groups
await withTaskGroup(of: Data.self) { group in
    let photoNames = await listPhotos(inGallery: "Summer Vacation")
    for name in photoNames {
        group.addTask {
            return await downloadPhoto(named: name)
        }
    }

    for await photo in group {
        show(photo)
    }
}
```

```swift
// From src-6 §Tasks and Task Groups
let photos = await withTaskGroup(of: Data.self) { group in
    let photoNames = await listPhotos(inGallery: "Summer Vacation")
    for name in photoNames {
        group.addTask {
            return await downloadPhoto(named: name)
        }
    }

    var results: [Data] = []
    for await photo in group {
        results.append(photo)
    }

    return results
}
```

```swift
// From src-6 §Task Cancellation
let photos = await withTaskGroup { group in
    let photoNames = await listPhotos(inGallery: "Summer Vacation")
    for name in photoNames {
        let added = group.addTaskUnlessCancelled {
            Task.isCancelled ? nil : await downloadPhoto(named: name)
        }
        guard added else { break }
    }

    var results: [Data] = []
    for await photo in group {
        if let photo { results.append(photo) }
    }
    return results
}
```

```swift
// From src-6 §Task Cancellation
let task = await Task.withTaskCancellationHandler {
    // ...
} onCancel: {
    print("Canceled!")
}

// ... some time later...
task.cancel()  // Prints "Canceled!"
```

```swift
// From src-6 §Unstructured Concurrency
let newPhoto = // ... some photo data ...
let handle = Task {
    return await add(newPhoto, toGalleryNamed: "Spring Adventures")
}
let result = await handle.value
```

```swift
// From src-6 §The Main Actor
@MainActor
func show(_: Data) {
    // ... UI code to display the photo ...
}
```

```swift
// From src-6 §The Main Actor
func downloadAndShowPhoto(named name: String) async {
    let photo = await downloadPhoto(named: name)
    await show(photo)
}
```

```swift
// From src-6 §The Main Actor
let photo = await downloadPhoto(named: "Trees at Sunrise")
Task { @MainActor in
    show(photo)
}
```

```swift
// From src-6 §The Main Actor
@MainActor
struct PhotoGallery {
    var photoNames: [String]
    func drawUI() { /* ... other UI code ... */ }
}
```

```swift
// From src-6 §The Main Actor
@MainActor
protocol View { /* ... */ }

// Implicitly @MainActor
struct PhotoGalleryView: View { /* ... */ }
```

```swift
// From src-6 §The Main Actor
struct PhotoGallery {
    @MainActor var photoNames: [String]
    var hasCachedPhotos = false

    @MainActor func drawUI() { /* ... UI code ... */ }
    func cachePhotos() { /* ... networking code ... */ }
}
```

```swift
// From src-6 §Actors
actor TemperatureLogger {
    let label: String
    var measurements: [Int]
    private(set) var max: Int

    init(label: String, measurement: Int) {
        self.label = label
        self.measurements = [measurement]
        self.max = measurement
    }
}
```

```swift
// From src-6 §Actors
let logger = TemperatureLogger(label: "Outdoors", measurement: 25)
print(await logger.max)
// Prints "25".
```

```swift
// From src-6 §Actors
extension TemperatureLogger {
    func update(with measurement: Int) {
        measurements.append(measurement)
        if measurement > max {
            max = measurement
        }
    }
}
```

```swift
// From src-6 §Actors
print(logger.max)  // Error
```

```swift
// From src-6 §Actors
extension TemperatureLogger {
    func convertFahrenheitToCelsius() {
        for i in measurements.indices {
            measurements[i] = (measurements[i] - 32) * 5 / 9
        }
    }
}
```

```swift
// From src-6 §Sendable Types
struct TemperatureReading: Sendable {
    var measurement: Int
}

extension TemperatureLogger {
    func addReading(from reading: TemperatureReading) {
        measurements.append(reading.measurement)
    }
}

let logger = TemperatureLogger(label: "Tea kettle", measurement: 85)
let reading = TemperatureReading(measurement: 45)
await logger.addReading(from: reading)
```

```swift
// From src-6 §Sendable Types
struct FileDescriptor {
    let rawValue: Int
}

@available(*, unavailable)
extension FileDescriptor: Sendable {}
```

## Caveats and pitfalls

- "When you write concurrent code, you don't know ahead of time what code will run at the same time, and you might not always know the order that code will run."
  (SRC: src-6 §Concurrency)
- "Some data races can't be detected until your code is running; these data races terminate code execution."
  (SRC: src-6 §Concurrency)
- "When an asynchronous function resumes, Swift doesn't make any guarantee about which thread that function will run on."
  (SRC: src-6 §Concurrency)
- "There's no safe way to wrap asynchronous code so you can call it from synchronous code and wait for the result. The Swift standard library intentionally omits this unsafe functionality — trying to implement it yourself can lead to problems like subtle races, threading issues, and deadlocks."
  (SRC: src-6 §Defining and Calling Asynchronous Functions)
- "There's no way to take a bottom-up approach, because synchronous code can't ever call asynchronous code."
  (SRC: src-6 §Defining and Calling Asynchronous Functions)
- "There's no guarantee about the order that child tasks complete, so the photos from this gallery can be shown in any order."
  (SRC: src-6 §Tasks and Task Groups)
- "Because the task is still running when the cancellation handler starts, avoid sharing state between the task and its cancellation handler, which could create a race condition."
  (SRC: src-6 §Task Cancellation)
- "Unlike tasks that are part of a task group, an *unstructured task* doesn't have a parent task. You have complete flexibility to manage unstructured tasks in whatever way your program needs, but you're also completely responsible for their correctness."
  (SRC: src-6 §Unstructured Concurrency)
- Accessing an actor's properties without `await` from outside the actor produces a compile-time error (SRC: src-6 §Actors).
- A class with mutable properties that doesn't serialize access can produce unpredictable and incorrect results when passed across concurrency domains (SRC: src-6 §Sendable Types).

## Related claims worth verifying

- The `@globalActor` attribute is referenced for defining custom singleton global actors but is not fully described here (SRC: src-6 §Global Actors). Likely needs another source (Swift Attributes reference).
- Detailed semantic requirements for `Sendable` are deferred to the `Sendable` protocol reference (SRC: src-6 §Sendable Types). Likely needs another source.
- The `Task` type's broader API for managing detached tasks is referenced but not detailed here (SRC: src-6 §Unstructured Concurrency). Likely needs another source.
