---
id: src-23
url: https://developer.apple.com/videos/play/wwdc2023/10170/
title: Beyond the basics of structured concurrency
author: Apple — Evan Wilde
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "Structured concurrency enables you to reason about concurrent code using well-defined points where execution branches off and runs concurrently, and where results from that execution rejoin, similar to how 'if'-blocks and 'for'-loops define how control-flow behaves in synchronous code."
> (SRC: src-23 §00:56)

> "Structured tasks are created using 'async let' and task groups, while unstructured tasks are created using Task and Task.detached."
> (SRC: src-23 §01:28)

> "Structured tasks live to the end of the scope where they are declared, like local variables, and are automatically cancelled when they go out of scope, making it clear how long the task will live."
> (SRC: src-23 §01:37)

> "Task cancellation is used to signal that the app no longer needs the result of a task and the task should stop and either return a partial result or throw an error."
> (SRC: src-23 §03:48)

> "A task-local value is a piece of data associated with a given task, or more precisely, a task hierarchy. It's like a global variable, but the value bound to the task-local value is only available from the current task hierarchy."
> (SRC: src-23 §13:56)

- Concurrent execution is triggered when you use an `async let`, a task group, or create a Task or detached task (SRC: src-23 §01:13).
- Results rejoin the current execution at a suspension point, indicated by an `await` (SRC: src-23 §01:20).
- Priority is the way to communicate to the system how urgent a given task is (SRC: src-23 §08:42).
- A priority inversion happens when a high-priority task is waiting on the result of a lower-priority task (SRC: src-23 §09:04).

## Behaviors and patterns

### Task hierarchy / task tree

- Whenever possible, prefer structured Tasks; the benefits of structured concurrency do not always apply to unstructured tasks (SRC: src-23 §01:48).
- `async let` is convenient when there is a known number of child tasks to create; these tasks form a structured relationship with their parent task (SRC: src-23 §02:47).
- A task group can create one child task per item (e.g., one per ingredient) for concurrent processing (SRC: src-23 §03:01).
- The parent-child hierarchy of tasks forms a tree called the task tree, with arrows pointing from parent to child (SRC: src-23 §03:19).

### Cancellation

- Structured tasks are cancelled implicitly when they go out of scope (SRC: src-23 §04:10).
- `cancelAll` on a task group cancels all active children and any future child tasks added to the group (SRC: src-23 §04:14).
- Unstructured tasks are cancelled explicitly with the `cancel` function (SRC: src-23 §04:21).
- Cancelling the parent task results in the cancellation of all child tasks (SRC: src-23 §04:26).
- Cancellation is cooperative; child tasks aren't immediately stopped — it sets the `isCancelled` flag and acting on it is up to your code (SRC: src-23 §04:32).
- Cancellation is a race: if cancelled before the check, the function may throw; if cancelled after the guard executes, the program carries on (SRC: src-23 §04:43).
- `Task.checkCancellation` throws a `CancellationError` if the task was cancelled (SRC: src-23 §05:00).
- Check task cancellation status before starting any expensive work to verify the result is still necessary (SRC: src-23 §05:08).
- Cancellation checking is synchronous, so any function (async or sync) that should react to cancellation can check the cancellation status before continuing (SRC: src-23 §05:15).
- `withTaskCancellationHandler` is useful when you must respond to cancellation while the task is suspended and no code is running (e.g., implementing an `AsyncSequence`) (SRC: src-23 §05:27).
- The cancellation handler runs immediately, so any state shared between the handler and the main body is shared mutable state that runs concurrently and must be protected (SRC: src-23 §07:16).
- Actors are not the right tool for shared state in a cancellation handler because you can't guarantee the order operations run on an actor, so you can't ensure cancellation runs first (SRC: src-23 §07:38).
- Atomics (Swift Atomics package), dispatch queues, or locks let you synchronize shared state and cancel a running state machine without introducing an unstructured task in the cancellation handler (SRC: src-23 §07:51).
- The task tree automatically propagates task cancellation information; the Swift runtime handles it safely instead of you managing a cancellation token (SRC: src-23 §08:10).
- Cancellation does not stop a task from running; it signals the task to stop running as soon as possible, and your code must check (SRC: src-23 §08:21).

### Priority and priority escalation

- By default, child tasks inherit their priority from their parent (SRC: src-23 §09:15).
- When a higher-priority task awaits a result, the priority of all child tasks in the task tree is escalated, avoiding priority inversion (SRC: src-23 §09:33).
- Awaiting the next result of a task group escalates all child tasks in the group, since you don't know which one is most likely to complete next (SRC: src-23 §09:57).
- The concurrency runtime uses priority queues to schedule tasks, so higher-priority tasks are selected to run before lower-priority tasks (SRC: src-23 §10:07).
- A task keeps the escalated priority for the remainder of its lifetime; it's not possible to undo a priority escalation (SRC: src-23 §10:16).

### Limiting concurrency in task groups

- To bound concurrency, replace an unbounded loop with one that starts up to the maximum number of concurrent tasks, then add a new task each time an earlier task finishes (SRC: src-23 §10:56).
- Pattern: create up to max concurrent tasks; once max is running, wait for one to finish; if the stop condition isn't met, create a new task to keep making progress (SRC: src-23 §11:28).

### Discarding task groups (Swift 5.9)

- `withDiscardingTaskGroup` is new in Swift 5.9; discarding task groups don't hold onto the results of completed child tasks (SRC: src-23 §12:23).
- Resources used by tasks are freed immediately after the task finishes in a discarding task group (SRC: src-23 §12:27).
- Discarding task groups automatically clean up their children, so there is no need to explicitly cancel the group and clean up (SRC: src-23 §12:42).
- Discarding task groups have automatic sibling cancellation: if any child task throws an error, all remaining tasks are automatically cancelled (SRC: src-23 §12:48).
- Throwing a sentinel error (e.g., `TimeToCloseError`) from a discarding task group automatically ends all sibling tasks (SRC: src-23 §13:02).
- Helpful for reducing memory consumption when many tasks don't need to return anything, like processing a stream of requests (SRC: src-23 §13:18).

### Task-local values

- Task-local values are declared as static properties with the `@TaskLocal` property wrapper (SRC: src-23 §14:10).
- It's good practice to make the task local optional; tasks without the value set return a default, easily represented by a nil optional (SRC: src-23 §14:16).
- An unbound task local contains its default value (SRC: src-23 §14:28).
- Task-local values can't be assigned to explicitly; they must be bound for a specific scope (SRC: src-23 §14:39).
- The binding lasts for the duration of the scope and reverts back to the original value at the end of the scope (SRC: src-23 §14:46).
- Each task has an associated place for task-local values; only the task that binds the value stores it, children do not (SRC: src-23 §14:54).
- Lookup of a task-local value involves recursively walking each parent until a task with that value is found; reaching a root with no parent yields the default (SRC: src-23 §15:13).
- The Swift runtime is optimized to make these queries faster: instead of walking the tree, there is a direct reference to the task with the key (SRC: src-23 §15:34).
- The recursive structure allows shadowing values without losing the former value; binding inside a child scope shadows until the scope returns (SRC: src-23 §15:44).
- All tasks except detached tasks inherit task-local values from the current task (SRC: src-23 §18:37).

### Logging and tracing with task-local values

- On Apple devices, continue using OSLog APIs directly; for parts moving to the cloud, use SwiftLog (SRC: src-23 §16:57).
- SwiftLog is a logging API package with multiple backing implementations, allowing you to drop in a logging backend without changing your server code (SRC: src-23 §17:08).
- `MetadataProvider` is a new API in SwiftLog 1.5; implementing one abstracts logging logic and ensures consistent metadata is emitted (SRC: src-23 §17:19).
- The metadata provider uses a dictionary-like structure mapping a name to the value being logged; it can read task-local values like an `orderID` and add them automatically (SRC: src-23 §17:34).
- `MetadataProvider.multiplex` combines multiple metadata providers into a single object so multiple libraries can each define their own (SRC: src-23 §17:51).
- Logs automatically include information from the metadata provider, so you don't include it in each log message (SRC: src-23 §18:09).

### Distributed tracing

- The Swift Concurrency instrument gives insight into the relationships between structured tasks (SRC: src-23 §19:11).
- The HTTP traffic instrument only shows traces for events happening locally; it shows a grey box while waiting for a response from the server (SRC: src-23 §19:31).
- The Swift Distributed Tracing package has an implementation of the OpenTelemetry protocol, so existing tracing solutions like Zipkin and Jaeger work out of the box (SRC: src-23 §20:04).
- Distributed tracing instruments code with spans using the `withSpan` API rather than per-function traces (SRC: src-23 §20:35).
- Spans assign names to regions of code reported in the tracing system and don't need to cover an entire function (SRC: src-23 §20:43).
- `withSpan` annotates tasks with additional trace IDs and metadata, allowing the tracing system to merge task trees into a single trace (SRC: src-23 §20:56).
- Span attributes attach additional metadata (e.g., order ID), so you don't clutter the span name (SRC: src-23 §21:27).
- Using `#function` as a span name auto-fills the span name with the function name (SRC: src-23 §21:36).
- Spans typically include HTTP status codes, request/response sizes, start/end times, and other metadata (SRC: src-23 §21:51).
- If a task fails and throws an error, that information is presented in the span and reported in the tracing system (SRC: src-23 §22:18).
- The tracing system automatically picks up traces and relates them across machines in a distributed system, indicating spans running on different machines (SRC: src-23 §22:52).
- Swift Distributed Tracing leverages task-local values, built on task trees, to automatically propagate information needed for reliable cross-node traces (SRC: src-23 §23:26).

## Code examples

```swift
// From src-23 §05:00
// Throwing on cancellation
try Task.checkCancellation()
// Throws CancellationError if the current task was cancelled.
```

```swift
// From src-23 §05:42 (withTaskCancellationHandler in an AsyncSequence)
// Detect cancellation while suspended (no code running) by using
// withTaskCancellationHandler so the handler can break the for-loop.
```

```swift
// From src-23 §07:51 (synchronizing shared state in a cancellation handler)
// Using atomics from Swift Atomics (or a dispatch queue / locks) to
// synchronize the state machine flagged by isRunning, allowing the
// cancellation handler to cancel the running state machine without
// introducing an unstructured task.
```

```swift
// From src-23 §11:03 (bounded concurrency in a task group)
// Replace the original loop over each ingredient with a loop that starts
// up to the maximum number of chopping tasks. Then a second loop waits
// for one task to finish, and while there are still ingredients to chop,
// adds a new task to chop the next ingredient.
```

```swift
// From src-23 §12:23 (withDiscardingTaskGroup, Swift 5.9)
// Discarding task groups don't hold onto results of completed child tasks;
// resources are freed immediately. Throwing TimeToCloseError ends all
// sibling shifts via automatic sibling cancellation.
```

```swift
// From src-23 §14:10 (declaring a task-local)
enum Kitchen {
    @TaskLocal static var cook: String?
}
// Bind for a scope:
Kitchen.$cook.withValue("Sakura") {
    // makeSoup() observes Kitchen.cook == "Sakura" here
}
```

```swift
// From src-23 §15:51 (shadowing a task-local in a nested scope)
// Bind `step` to "soup" in makeSoup, then rebind to "chop" in
// chopIngredients; the inner binding shadows until chopIngredients
// returns, where the original value is observed again.
```

```swift
// From src-23 §17:34 (SwiftLog MetadataProvider reading a task-local)
// Inside a metadata provider, check if the orderID task-local is defined
// and, if so, add it to the dictionary returned to the logging system.
```

```swift
// From src-23 §21:36 (withSpan with #function and span attributes)
// Use #function as the span name and attach the current order ID as a
// span attribute so the trace UI can show it without clutter.
```

## Caveats and pitfalls

- "Whenever possible, prefer structured Tasks. The benefits of structured concurrency discussed later do not always apply to unstructured tasks."
  (SRC: src-23 §01:48)
- "Cancellation is cooperative, so child tasks aren't immediately stopped. It simply sets the 'isCancelled' flag on that task. Actually acting on the cancellation is done in your code."
  (SRC: src-23 §04:32)
- "It's important to check the task cancellation status before starting any expensive work to verify that the result is still necessary."
  (SRC: src-23 §05:08)
- "Note that because the cancellation handler runs immediately, the state machine is shared mutable state between the cancellation handler and main body, which can run concurrently."
  (SRC: src-23 §07:16)
- "While actors are great for protecting encapsulated state, we want to modify and read individual properties on our state machine, so actors aren't quite the right tool for this. Furthermore, we can't guarantee the order that operations run on an actor, so we can't ensure that our cancellation will run first."
  (SRC: src-23 §07:30)
- "Cancellation does not stop a task from running, it only signals to the task that it has been cancelled and should stop running as soon a possible. It is up to your code to check for cancellation."
  (SRC: src-23 §08:21)
- "The task keeps the escalated priority for the remainder of its lifetime. It's not possible to undo a priority escalation."
  (SRC: src-23 §10:16)
- "All tasks, except detached tasks, inherit task-local values from the current task."
  (SRC: src-23 §18:41)

## Related claims worth verifying

- Mentions the WWDC 2021 sessions "Explore structured concurrency in Swift" and "Swift concurrency: Behind the scenes" as background (SRC: src-23 §00:20). Likely needs another source for full coverage.
- References the Swift Atomics package as an option for synchronization (SRC: src-23 §07:51). Likely needs another source for API details.
- References SwiftLog 1.5's `MetadataProvider` and the `multiplex` function (SRC: src-23 §17:19). Likely needs another source for full API.
- Mentions Swift Distributed Tracing's OpenTelemetry implementation working with Zipkin and Jaeger (SRC: src-23 §20:04). Likely needs another source.
- Points to the swift-distributed-tracing-extras repository for more span examples (SRC: src-23 §22:11). Likely needs another source.
- References sessions "Visualize and optimize Swift concurrency" and "Analyze HTTP Traffic in instruments" (SRC: src-23 §19:17, §19:23). Likely needs another source.
