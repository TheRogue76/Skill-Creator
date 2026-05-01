---
id: src-59
url: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0304-structured-concurrency.md
title: "SE-0304: Structured Concurrency"
author: null
accessed: 2026-05-01
type: paper
status: complete
transcript_url: null
---

## Key concepts

> "Structured concurrency solves this by asking programmers to organize their use of concurrency into high-level tasks and their child component tasks. These tasks become the primary units of concurrency, rather than lower-level concepts like threads. Structuring concurrency this way allows information to naturally flow up and down the hierarchy of tasks which would otherwise require carefully-written support at every level of abstraction and on every thread transition."
> (SRC: src-59 §Structured concurrency)

> "A task is the basic unit of concurrency in the system. Every asynchronous function is executing in a task. In other words, a _task_ is to _asynchronous functions_, what a _thread_ is to _synchronous functions_."
> (SRC: src-59 §Tasks)

> "An asynchronous function can create a child task.  Child tasks inherit some of the structure of their parent task, including its priority, but can run concurrently with it.  However, this concurrency is bounded: a function that creates a child task must wait for it to end before returning."
> (SRC: src-59 §Child tasks)

> "A *task group* defines a scope in which one can create new child tasks programmatically. As with all child tasks, the child tasks within the task group scope must complete when the scope exits, and will be implicitly cancelled first if the scope exits with a thrown error."
> (SRC: src-59 §Task groups and child tasks)

> "Task groups are created using `withTaskGroup` in any asynchronous context, providing a scope in which new tasks can be created and executed concurrently."
> (SRC: src-59 §Task Groups)

> "A task can be cancelled asynchronously by any context that has a reference to a task or one of its parent tasks. Cancellation can be triggered explicitly by calling `cancel()` on the task handle. Cancellation can also trigger automatically, for example when a parent task throws an error out of a scope with unawaited child tasks."
> (SRC: src-59 §Cancellation)

> "The effect of cancellation within the cancelled task is fully cooperative and synchronous. That is, cancellation has no effect at all unless something checks for cancellation."
> (SRC: src-59 §Cancellation)

> "A task is associated with a specific priority. Task priority may inform decisions an executor makes about how and when to schedule tasks submitted to it. An executor may utilize priority information to attempt to run higher priority tasks first, and then continuing to serve lower priority tasks. It may also use priority information to affect the platform thread priority."
> (SRC: src-59 §Task priorities)

> "Child tasks automatically inherit their parent task's priority. Detached tasks do not inherit priority (or any other information) because they semantically do not have a parent task."
> (SRC: src-59 §Task priorities)

> "A *detached task* is an unstructured task that is independent of the context in which it is created, meaning that it does not inherit priority, task-local values, or the actor context. A new detached task can be created with the  `Task.detached` function"
> (SRC: src-59 §Detached tasks)

> "[SE-0317 `async let`](0317-async-let.md) provides syntactic sugar for the creation of heterogenous child tasks, capturing their values in local variables that use [effectful properties](0310-effectful-readonly-properties.md) to wait for the result of the child task's completion."
> (SRC: src-59 §async let to create child tasks within a scope)

- The `Task` type describes a task and can be used to query or cancel that task; it is also used as a namespace for operations on the currently-executing task (SRC: src-59 §The Task type).
- `Task` is declared as `struct Task<Success: Sendable, Failure: Error>: Equatable, Hashable, Sendable` (SRC: src-59 §The Task type).
- An *unstructured task* is created with the `Task { ... }` initializer; the resulting handle can be used to retrieve the value, cancel the task, or query its status (SRC: src-59 §Unstructured tasks).
- `CancellationError` is "The default cancellation thrown when a task is cancelled" and is "thrown automatically by `Task.checkCancellation()`, if the current task has been cancelled" (SRC: src-59 §Cancellation).

## Behaviors and patterns

- All asynchronous functions run as part of some task; a task runs one function at a time and a single task has no concurrency (SRC: src-59 §Tasks).
- When a function makes an `async` call, the called function is still running as part of the same task; when it returns, the caller resumes on the same task (SRC: src-59 §Tasks).
- A task can be in one of three states: suspended (schedulable or waiting), running, or completed (SRC: src-59 §Tasks).
- Tasks serve three high-level purposes: carrying scheduling info such as priority, serving as a handle for cancellation/queries/manipulation, and carrying user-provided task-local data (SRC: src-59 §Tasks).
- A function that creates a child task must wait for it to end before returning; this bounded concurrency lets functions reason locally about all current work and makes child task creation more efficient (SRC: src-59 §Child tasks).
- In SE-0304, the way to create child tasks is only within a `TaskGroup`; a follow-up proposal (`async let`) enables creation in any asynchronous context (SRC: src-59 §Child tasks).
- Child tasks within a task group scope must complete when the scope exits; if the scope exits with a thrown error, outstanding child tasks are implicitly cancelled before being awaited (SRC: src-59 §Task groups and child tasks).
- A child task does not persist beyond the scope in which it was created — by scope exit, it has either completed or will be implicitly awaited (SRC: src-59 §Task groups and child tasks).
- There is no way for a reference to a child task to escape the scope in which the child task is created; this preserves structured concurrency and unlocks compiler/runtime optimizations (SRC: src-59 §Task groups and child tasks).
- Swift's `@Sendable` closure checking is conservative and forbids mutation of captured `var` from inside `addTask` closures, even though child tasks complete before `withTaskGroup` returns (SRC: src-59 §Task groups and child tasks).
- A program can use `@main` with an `async throws main()`; semantically Swift creates a new task to execute `main()`, and program terminates on its completion. Top-level code follows the same model (SRC: src-59 §Asynchronous programs).
- Cancellation has two immediate effects: (1) a cancelled flag is set on the task and is never cleared; (2) any registered cancellation handlers are immediately run (SRC: src-59 §Cancellation).
- Functions that check for cancellation conventionally report it by throwing `CancellationError()`; they must be throwing functions and calls to them must be decorated with some form of `try` (SRC: src-59 §Cancellation).
- Asynchronous functions should respond to cancellation by promptly throwing or returning; usually relying on lower-level functions (I/O, `Task.value`) to check for cancellation is sufficient (SRC: src-59 §Cancellation).
- Functions doing significant synchronous computation should periodically check `Task.isCancelled` or call `try Task.checkCancellation()` (SRC: src-59 §Cancellation).
- No information is passed to the task about why it was cancelled; cancellation is intended to be lightweight, not a secondary inter-task communication channel (SRC: src-59 §Cancellation).
- Unstructured tasks are not bound to the lifetime of the creating task; they are useful for fire-and-forget work or initiating async work from synchronous code, but cannot use some optimizations available to child tasks (SRC: src-59 §Unstructured tasks).
- `Task` initializer inherits priority, task-local values, and actor isolation from the calling context; the closure becomes actor-isolated to the actor whose context it was formed in (SRC: src-59 §Context inheritance).
- If `Task { }` is called outside any task, it consults the runtime to infer priority, checks fallback storage for task-locals, and runs on the global concurrent executor non-isolated (SRC: src-59 §Context inheritance).
- `Task.detached` creates an unstructured task that does NOT inherit priority, task-local values, or the actor context (SRC: src-59 §Detached tasks).
- The `Task` initializer is `@discardableResult` because the task immediately executes and runs to completion even if the handle is unused — common for fire-and-forget operations (SRC: src-59 §Unstructured tasks).
- Closures passed to `Task { ... }`, `Task.detached`, and `TaskGroup.addTask` are not required to write `self.` explicitly, since the closure executes immediately and `self.` would not communicate useful retain-cycle information (SRC: src-59 §Implicit "self").
- `TaskPriority` general values from highest to lowest are: `.high`, `.medium`, `.low`, `.background` (SRC: src-59 §Task priorities (Detailed)).
- Apple platform aliases: `.userInitiated` aliases `.high`; `.utility` aliases `.low`; `.background` exists as-is (SRC: src-59 §Task priorities (Detailed)).
- `Task.currentPriority` returns the current task's priority; if no task is available, returns the best approximation of the current thread's priority (e.g. `.userInitiated` for the main thread) (SRC: src-59 §Task priorities (Detailed)).
- Priorities can be escalated in two situations: (1) actor priority inversion — task may temporarily run at higher priority while on the actor's thread (does not affect child tasks or reported priority); (2) when a higher-priority task awaits a lower-priority task handle, the lower task's priority is permanently increased and propagates to its children (SRC: src-59 §Priority Escalation).
- `withUnsafeCurrentTask` provides scoped access to the current task (or `nil` if invoked outside any task); it may be called from synchronous or asynchronous contexts (SRC: src-59 §UnsafeCurrentTask type).
- `UnsafeCurrentTask` is unsafe because some of its APIs are only safe to call from within the task itself; storing it for "use later" is unsafe, and use from another task is undefined behavior (SRC: src-59 §UnsafeCurrentTask type).
- `Task.suspend()` voluntarily suspends the current task to give other tasks a chance to run — useful in tight CPU-bound loops without natural suspend points (SRC: src-59 §Voluntary Suspension).
- `Task.sleep(nanoseconds:)` is throwing; it throws `CancellationError` if the task is cancelled while sleeping, without waiting for the full duration (SRC: src-59 §Voluntary Suspension).
- `withTaskCancellationHandler(operation:onCancel:)` does not create a new task; the handler runs `@Sendable` and may run at any time. If the task is already cancelled when called, the handler runs immediately before `operation` (SRC: src-59 §Cancellation handlers).
- Cancellation handlers are useful for bridging non-async, event-driven APIs (e.g. cancelling a `URLSessionTask` when the surrounding async task is cancelled) (SRC: src-59 §Cancellation handlers).
- `withTaskGroup` runs a non-throwing task group; `withThrowingTaskGroup` runs a throwing variant. When the group returns it implicitly awaits all child tasks (SRC: src-59 §Task Groups).
- Tasks added via `group.addTask` are only cancelled if `cancelAll()` was invoked, the group's parent task was cancelled, or the body has thrown (SRC: src-59 §Task Groups).
- Postcondition: once `withTaskGroup` returns, the group is guaranteed to be empty (SRC: src-59 §Task Groups).
- `TaskGroup` has no public initializers; the instance is passed into the `body` and must not be copied out — programmer discipline; runtime asserts on use after scope exit (SRC: src-59 §Task Groups).
- `addTask` always succeeds in adding a child task — even if the group/task has already been cancelled, in which case the new child starts in the cancelled state (SRC: src-59 §Creating TaskGroup child tasks).
- `addTaskUnlessCancelled` returns `Bool`: `true` if the task was created, `false` if the group was cancelled and no task was added (SRC: src-59 §Creating TaskGroup child tasks).
- Cancelling an individual child task via its handle does not cancel the entire group or its siblings (SRC: src-59 §Creating TaskGroup child tasks).
- `group.next()` returns child task results in completion order (not submission order); returns `nil` when the group is empty (SRC: src-59 §Querying tasks in the group).
- `TaskGroup` and `ThrowingTaskGroup` conform to `AsyncSequence`, enabling `for await result in group` and `for try await result in group` (SRC: src-59 §Querying tasks in the group).
- `nextResult()` on a throwing group returns `Result<ChildTaskResult, Error>?` so callers can handle individual task errors instead of having them rethrow (SRC: src-59 §Querying tasks in the group).
- A task group can be cancelled in three ways: (1) error thrown out of the `withTaskGroup` body; (2) the task running the group is cancelled; (3) `cancelAll()` is invoked. In all cases, all tasks become cancelled and any new tasks start out cancelled (SRC: src-59 §Task group cancellation).
- `cancelAll()` may be called from within child tasks; "Any results, including errors thrown by tasks affected by this cancellation, are silently discarded" (SRC: src-59 §Task group cancellation).
- `group.isCancelled` reflects both explicit `cancelAll()` and implicit cancellation due to the parent task being cancelled (SRC: src-59 §Task group cancellation).
- `addTask` defaults child priority to that of the parent task creating the group; explicit `priority:` may be passed but it is "recommended to not specify priority manually" (SRC: src-59 §Creating TaskGroup child tasks).
- The `group` reference MUST NOT escape into another task; `next()` MUST be awaited from the task that originally created the group (SRC: src-59 §Querying tasks in the group).
- Child tasks within a task group are scheduled by default on the default global concurrent executor (SRC: src-59 §Task Groups).
- Tasks run to completion even if the task handle is unused; you do not need to retain the handle for the task to complete (SRC: src-59 §Unstructured tasks).

## Code examples

```swift
// From src-59 §Task groups and child tasks
func makeDinner() async throws -> Meal {
  // Prepare some variables to receive results from our concurrent child tasks
  var veggies: [Vegetable]?
  var meat: Meat?
  var oven: Oven?

  enum CookingStep {
    case veggies([Vegetable])
    case meat(Meat)
    case oven(Oven)
  }

  // Create a task group to scope the lifetime of our three child tasks
  try await withThrowingTaskGroup(of: CookingStep.self) { group in
    group.addTask {
      try await .veggies(chopVegetables())
    }
    group.addTask {
      await .meat(marinateMeat())
    }
    group.addTask {
      try await .oven(preheatOven(temperature: 350))
    }

    for try await finishedStep in group {
      switch finishedStep {
        case .veggies(let v): veggies = v
        case .meat(let m): meat = m
        case .oven(let o): oven = o
      }
    }
  }

  let dish = Dish(ingredients: [veggies!, meat!])
  return try await oven!.cook(dish, duration: .hours(3))
}
```

```swift
// From src-59 §Task groups and child tasks (dynamic child tasks)
func chopVegetables() async throws -> [Vegetable] {
  try await withThrowingTaskGroup(of: Vegetable.self) { group in
    var rawVeggies: [Vegetable] = gatherRawVeggies()
    var choppedVeggies: [Vegetable] = []

    for v in rawVeggies {
      group.addTask {
        try await v.chopped()
      }
    }

    while let choppedVeggie = try await group.next() {
      choppedVeggies.append(choppedVeggie)
    }

    return choppedVeggies
  }
}
```

```swift
// From src-59 §Cancellation
func chop(_ vegetable: Vegetable) async throws -> Vegetable {
  try Task.checkCancellation() // automatically throws `CancellationError`
  // chop chop chop ...

  guard !Task.isCancelled else {
    print("Cancelled mid-way through chopping of \(vegetable)!")
    throw CancellationError()
  }
  // chop some more, chop chop chop ...
}
```

```swift
// From src-59 §Unstructured tasks
let dinnerHandle = Task {
  try await makeDinner()
}

let dinner = try await dinnerHandle.value
dinnerHandle.cancel()
```

```swift
// From src-59 §Detached tasks
let dinnerHandle = Task.detached {
  try await makeDinner()
}
```

```swift
// From src-59 §Cancellation handlers
func download(url: URL) async throws -> Data? {
  var urlSessionTask: URLSessionTask?

  return try withTaskCancellationHandler {
    return try await withUnsafeThrowingContinuation { continuation in
      urlSessionTask = URLSession.shared.dataTask(with: url) { data, _, error in
        if let error = error {
          continuation.resume(throwing: error)
        } else {
          continuation.resume(returning: data)
        }
      }
      urlSessionTask?.resume()
    }
  } onCancel: {
    urlSessionTask?.cancel() // runs immediately when cancelled
  }
}
```

```swift
// From src-59 §Task group cancellation
func chopVegetables() async throws -> [Vegetable] {
  var veggies: [Vegetable] = []

  try await withThrowingTaskGroup(of: Vegetable.self) { group in
    print(group.isCancelled) // prints false

    group.addTask {
      group.cancelAll() // Cancel all work in the group
      throw UnfortunateAccidentWithKnifeError()
    }
    group.addTask {
      return try await chop(Onion())
    }

    do {
      while let veggie = try await group.next() {
        veggies.append(veggie)
      }
    } catch {
      print(group.isCancelled) // prints true now
      let added = group.addTaskUnlessCancelled {
        try await chop(SweetPotato())
      }
      print(added) // prints false, no child was added to the cancelled group
    }
  }

  return veggies
}
```

```swift
// From src-59 §async let to create child tasks within a scope
func makeDinner() async throws -> Meal {
  async let veggies = chopVegetables()
  async let meat = marinateMeat()
  async let oven = preheatOven(temperature: 350)

  let dish = Dish(ingredients: await [try veggies, meat])
  return await oven.cook(dish, duration: .hours(3))
}
```

```swift
// From src-59 §The Task type
struct Task<Success: Sendable, Failure: Error>: Equatable, Hashable, Sendable { ... }

extension Task {
  var value: Success { get async throws }
  var result: Result<Success, Failure> { get async }
  func cancel()
  var isCancelled: Bool { get }
}
```

```swift
// From src-59 §Task priorities (Detailed)
struct TaskPriority: Codable, Comparable, RawRepresentable, Sendable {
  var rawValue: UInt8 { get set }
  init(rawValue: UInt8)
}

extension TaskPriority {
  static var high: TaskPriority { ... }
  static var medium: TaskPriority { ... }
  static var low: TaskPriority { ... }
  static var background: TaskPriority { ... }

  static var userInitiated: TaskPriority { ... } // alias for .high
  static var utility: TaskPriority { ... }       // alias for .low
}

extension Task where Success == Never, Failure == Never {
  static var currentPriority: TaskPriority { ... }
}
```

## Caveats and pitfalls

- "Swift's `@Sendable` closure checking has to be conservative, unless we give it special knowledge of task groups' semantics." — mutation of captured `var` from inside `addTask` closures is rejected even though it would be safe in principle (SRC: src-59 §Task groups and child tasks).
- "the `group` object MUST NOT escape into another task. The `group.next()` MUST be awaited from the task that had originally created the group. It is not allowed to escape the group reference." (SRC: src-59 §Querying tasks in the group).
- "The unsafe task object must never be escaped or accessed from another task" — `UnsafeCurrentTask` use outside its task is undefined behavior (SRC: src-59 §UnsafeCurrentTask type).
- "It is therefore unsafe to store and "use later" an `UnsafeCurrentTask`." (SRC: src-59 §UnsafeCurrentTask type).
- "checking cancellation while concurrently setting cancellation may be slightly racy, i.e. if the `cancel` is performed from another thread, the `isCancelled` may not return `true`." (SRC: src-59 §Cancellation (Detailed)).
- "The `addTask` operation always succeeds in adding a new child task to the group, even if the task running the group has been cancelled or the group was cancelled explicitly with `group.cancelAll`. In cases where the task group has already been cancelled, the new child task will be created in the `cancelled` state." (SRC: src-59 §Creating TaskGroup child tasks).
- "Cancelling a specific task group child task does _not_ cancel the entire group or any of its siblings." (SRC: src-59 §Creating TaskGroup child tasks).
- "no information is passed to the task about why it was cancelled" — do not use cancellation as inter-task communication (SRC: src-59 §Cancellation).
- "Generally, it is recommended to not specify priority manually" when calling `addTask` (SRC: src-59 §Creating TaskGroup child tasks).
- "Any results, including errors thrown by tasks affected by this cancellation, are silently discarded." — when `cancelAll()` is invoked on a group (SRC: src-59 §Task group cancellation).
- "Detached tasks do not inherit priority (or any other information) because they semantically do not have a parent task." (SRC: src-59 §Task priorities).

## Related claims worth verifying

- The proposal references SE-0317 (`async let`) for full semantics of `async let`; SE-0304 itself only treats it as a future direction (SRC: src-59 §async let to create child tasks within a scope). Likely needs another source (SE-0317) for full `async let` rules.
- Task-local values are mentioned as inherited via `Task { }` and stored in synchronous fallback contexts; defined fully in SE-0311 (SRC: src-59 §Context inheritance). Likely needs another source (SE-0311).
- Custom executors are referenced as future work that would let `addTask`/`Task` accept executor parameters (SRC: src-59 §Task Groups). Likely needs another source.
- Actors and `@MainActor` interactions are referenced via SE-0306 and SE-0316 but not defined here (SRC: src-59 §Executors). Likely needs another source.
- Continuations (`withUnsafeThrowingContinuation`) are referenced but defined in SE-0300 (SRC: src-59 §Cancellation handlers). Likely needs another source.
