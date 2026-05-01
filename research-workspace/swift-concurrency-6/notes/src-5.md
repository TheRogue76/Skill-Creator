---
id: src-5
url: https://developer.apple.com/documentation/swift/task
title: Task | Apple Developer Documentation
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "A unit of asynchronous work."
> (SRC: src-5 §Task)

> "When you create an instance of `Task`, you provide a closure that contains the work for that task to perform. Tasks can start running immediately after creation; you don't explicitly start or schedule them."
> (SRC: src-5 §Overview)

> "A task's execution can be seen as a series of periods where the task ran. Each such period ends at a suspension point or the completion of the task. These periods of execution are represented by instances of `PartialAsyncTask`."
> (SRC: src-5 §Overview)

- `Task` is the type representing a unit of asynchronous work in Swift (SRC: src-5 §Task).
- `PartialAsyncTask` represents a single period of a task's execution between suspension points; unless implementing a custom executor, you don't directly interact with partial tasks (SRC: src-5 §Overview).

## Behaviors and patterns

- After creating a task, you use the instance to interact with it — for example, to wait for completion or to cancel it (SRC: src-5 §Overview).
- It is not a programming error to discard a reference to a task without waiting for it to finish or canceling it; a task runs regardless of whether you keep a reference to it (SRC: src-5 §Overview).
- Discarding the reference to a task gives up the ability to wait for that task's result or cancel it (SRC: src-5 §Overview).
- `Task` exposes class methods like `yield()` to support operations on the current task, which can be either a detached task or a child task (SRC: src-5 §Overview).
- Because the current-task methods are asynchronous, they are always invoked as part of an existing task (SRC: src-5 §Overview).
- Only code running as part of the task can interact with that task; to interact with the current task, call one of the static methods on `Task` (SRC: src-5 §Overview).
- Tasks include a shared mechanism for indicating cancellation, but not a shared implementation for how to handle cancellation (SRC: src-5 §Task Cancellation).
- The correct way to stop work on cancellation varies depending on the work being done (SRC: src-5 §Task Cancellation).
- It is the responsibility of the code running as part of the task to check for cancellation whenever stopping is appropriate (SRC: src-5 §Task Cancellation).
- In a long task with multiple pieces, you may need to check for cancellation at several points and handle cancellation differently at each point (SRC: src-5 §Task Cancellation).
- If you only need to throw an error to stop the work, call `Task.checkCancellation()` to check for cancellation (SRC: src-5 §Task Cancellation).
- Other responses to cancellation include returning the work completed so far, returning an empty result, or returning `nil` (SRC: src-5 §Task Cancellation).
- Cancellation is a purely Boolean state; there is no way to include additional information like the reason for cancellation (SRC: src-5 §Task Cancellation).
- The Boolean nature of cancellation reflects that a task can be canceled for many reasons, and additional reasons can accrue during the cancellation process (SRC: src-5 §Task Cancellation).
- Tasks are initialized by passing a closure containing the code that will be executed by the task (SRC: src-5 §Task closure lifetime).
- After the closure has run to completion, the task has completed (resulting in either a failure or a result value), and this closure is eagerly released (SRC: src-5 §Task closure lifetime).
- Retaining a task object does not indefinitely retain the closure, because any references the task holds are released after the task completes (SRC: src-5 §Task closure lifetime).
- Consequently, tasks rarely need to capture weak references to values (SRC: src-5 §Task closure lifetime).
- In an example with an actor holding a `Task<Void, Never>?`, capturing the actor as `weak` is unnecessary because as the task completes it lets go of the actor reference, breaking the reference cycle (SRC: src-5 §Task closure lifetime).
- The `Task` API surface includes initializers grouped under "Creating a Task", "Creating a Detached Task", and "Creating a Task that Starts Immediately" (SRC: src-5 §Creating a Task).
- Detached task creation is exposed via `Task.detached(name:priority:operation:)` and `Task.detached(name:executorPreference:priority:operation:)` overloads (SRC: src-5 §Creating a Detached Task).
- Tasks that start immediately are created via `Task.immediate(name:priority:executorPreference:operation:)` and `Task.immediateDetached(name:priority:executorPreference:operation:)` overloads (SRC: src-5 §Creating a Task that Starts Immediately).
- Task results are accessed via `value` and `result` properties (SRC: src-5 §Accessing Results).
- The current task's name is accessed via the `name` property (SRC: src-5 §Accessing the Current Task's Name).
- Task cancellation surface includes `CancellationError`, `cancel()`, instance and type `isCancelled` properties, `checkCancellation()`, and `withTaskCancellationHandler` variants (SRC: src-5 §Canceling Tasks).
- Suspending execution is provided through `Task.yield()`, `Task.sleep(nanoseconds:)`, `Task.sleep(for:tolerance:clock:)`, and `Task.sleep(until:tolerance:clock:)` (SRC: src-5 §Suspending Execution).
- Priority escalation is provided through `Task.escalatePriority(to:)` and `withTaskPriorityEscalationHandler(operation:onPriorityEscalated:)` (SRC: src-5 §Escalating Tasks).
- Tasks are comparable via `==`, `!=`, `hashValue`, and `hash(into:)` (SRC: src-5 §Comparing Tasks).
- Task priority can be inspected via `currentPriority` and `basePriority` (SRC: src-5 §Creating a Task).
- The page lists deprecated APIs including `Task.Group`, `Task.Handle`, `Task.Priority`, `Task.CancellationError()`, `getResult()`, `get()`, `sleep(_:)`, `suspend()`, `runDetached(priority:operation:)`, `withCancellationHandler(handler:operation:)`, and `withGroup(resultType:returning:body:)` (SRC: src-5 §Deprecated).

## Code examples

```swift
// From src-5 §Task closure lifetime
struct Work: Sendable {}

actor Worker {
    var work: Task<Void, Never>?
    var result: Work?

    deinit {
        // even though the task is still retained,
        // once it completes it no longer causes a reference cycle with the actor

        print("deinit actor")
    }

    func start() {
        work = Task {
            print("start task work")
            try? await Task.sleep(for: .seconds(3))
            self.result = Work() // we captured self
            print("completed task work")
            // but as the task completes, this reference is released
        }
        // we keep a strong reference to the task
    }
}
```

```swift
// From src-5 §Task closure lifetime
await Worker().start()
```

```other
// From src-5 §Task closure lifetime — expected output
start task work
completed task work
deinit actor
```

## Caveats and pitfalls

- "It's not a programming error to discard a reference to a task without waiting for that task to finish or canceling it. A task runs regardless of whether you keep a reference to it. However, if you discard the reference to a task, you give up the ability to wait for that task's result or cancel the task."
  (SRC: src-5 §Overview)
- "Tasks include a shared mechanism for indicating cancellation, but not a shared implementation for how to handle cancellation."
  (SRC: src-5 §Task Cancellation)
- "It's the responsibility of the code running as part of the task to check for cancellation whenever stopping is appropriate."
  (SRC: src-5 §Task Cancellation)
- "Cancellation is a purely Boolean state; there's no way to include additional information like the reason for cancellation."
  (SRC: src-5 §Task Cancellation)
- "Retaining a task object doesn't indefinitely retain the closure, because any references that a task holds are released after the task completes. Consequently, tasks rarely need to capture weak references to values."
  (SRC: src-5 §Task closure lifetime)

## Related claims worth verifying

- The page links to the Swift book's Concurrency chapter at https://docs.swift.org/swift-book/LanguageGuide/Concurrency.html for the language-level concurrency model that `Task` is part of (SRC: src-5 §Overview). Likely needs another source for the broader model.
- Detailed semantics of `Task.detached` vs. structured `Task` initializers are linked but not described on this page (SRC: src-5 §Creating a Detached Task). Likely needs another source.
- Behavior of "immediate" task variants (`Task.immediate`, `Task.immediateDetached`) is referenced but not defined here (SRC: src-5 §Creating a Task that Starts Immediately). Likely needs another source.
- Details of `withTaskCancellationHandler` and the `isolation:` overload are linked but not explained on this page (SRC: src-5 §Canceling Tasks). Likely needs another source.
- Details of `Task.sleep` overloads (`for:tolerance:clock:`, `until:tolerance:clock:`) and clocks are linked but not described here (SRC: src-5 §Suspending Execution). Likely needs another source.
- Priority escalation semantics via `escalatePriority(to:)` and `withTaskPriorityEscalationHandler` are linked but not described here (SRC: src-5 §Escalating Tasks). Likely needs another source.
