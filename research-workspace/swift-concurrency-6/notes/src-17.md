---
id: src-17
url: https://developer.apple.com/videos/play/wwdc2021/10134/
title: Explore structured concurrency in Swift
author: Apple — Kavon Farvardin & Joe Groff
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "Swift 5.5 introduces a new way to write concurrent programs, using a concept called structured concurrency."
> (SRC: src-17 §00:13)

> "The ideas behind structured concurrency are based on structured programming, which so intuitive that you rarely think about it."
> (SRC: src-17 §00:19)

> "A task provides a fresh execution context to run asynchronous code. Each task runs concurrently with respect to other execution contexts."
> (SRC: src-17 §04:05)

> "calling an async function does not create a new task for the call. You create tasks explicitly."
> (SRC: src-17 §04:26)

> "There are a few different flavors of tasks in Swift, because structured concurrency is about the balance between flexibility and simplicity."
> (SRC: src-17 §04:34)

> "To evaluate a concurrent binding, Swift will first create a new child task, which is a subtask of the one that created it."
> (SRC: src-17 §06:14)

> "A task group is a form of structured concurrency that is designed to provide a dynamic amount of concurrency."
> (SRC: src-17 §13:51)

> "Marking a task as canceled does not stop the task. It simply informs the task that its results are no longer needed."
> (SRC: src-17 §10:03)

> "task cancellation in Swift is cooperative. Your code must check for cancellation explicitly and wind down execution in whatever way is appropriate."
> (SRC: src-17 §11:04)

> "Swift also provides unstructured task APIs, which give you a lot more flexibility at the expense of needing a lot more manual management."
> (SRC: src-17 §19:00)

> "detached tasks are independent from their context. They're still unstructured tasks. Their lifetimes are not bound to their originating scope. But detached tasks don’t pick anything else up from their originating scope either."
> (SRC: src-17 §23:23)

- Structured programming with static scope makes control-flow and variable lifetime easy to understand (SRC: src-17 §01:15).
- Tasks are a new feature in Swift that work hand-in-hand with async functions (SRC: src-17 §04:00).
- Tasks are automatically scheduled to run in parallel when it is safe and efficient to do so (SRC: src-17 §04:14).
- The `async` keyword in front of a let binding turns it into a concurrent binding called an async-let (SRC: src-17 §05:54).
- Child tasks form a hierarchy called a task tree, which influences cancellation, priority, and task-local variables (SRC: src-17 §08:34).
- A task group is introduced by calling `withThrowingTaskGroup`, which provides a scoped group object to create child tasks that can throw (SRC: src-17 §13:58).

## Behaviors and patterns

- The completion-handler pattern prevents using structured control-flow for error handling, since errors can only be thrown out of a function, not into one (SRC: src-17 §02:23).
- The completion-handler pattern forces recursion instead of looping, because code that runs after the function completes must be nested within the handler (SRC: src-17 §02:35).
- With async/await, the function is annotated with `async` and `throws`, returns a value, and `await` marks where an asynchronous action happens with no nesting required (SRC: src-17 §02:55).
- Evaluating a sequential `let` has only one flow of execution: initializer is evaluated, then the value is bound, then later statements run (SRC: src-17 §05:18).
- For an async-let, two arrows simultaneously come out: the child task immediately begins downloading, and the parent task immediately binds the variable to a placeholder value (SRC: src-17 §06:25).
- The parent continues executing statements after the binding; upon reaching an expression needing the actual value, it awaits completion of the child task to fulfill the placeholder (SRC: src-17 §06:46).
- With async-let, you do not write `try await` on the right side of the binding; effects are observed by the parent only when the concurrently bound variables are used (SRC: src-17 §07:59).
- Concurrently bound variables have the same type as in a sequential binding; using them does not require a method call (SRC: src-17 §08:19).
- When calling from one async function to another, the same task is used to execute the call, so the callee inherits the task's attributes (SRC: src-17 §08:50).
- A new structured task created via async-let becomes a child of the task that the current function is running on (SRC: src-17 §09:01).
- Tasks are not children of a specific function, but their lifetime may be scoped to it (SRC: src-17 §09:09).
- Task tree rule: a parent task can only finish its work if all of its child tasks have finished, even in the face of abnormal control-flow (SRC: src-17 §09:19).
- If an awaited child task throws, Swift automatically marks any unawaited sibling tasks as canceled and awaits them before exiting the function (SRC: src-17 §09:53).
- When a task is canceled, all subtasks that are descendants of that task are automatically canceled too (SRC: src-17 §10:11).
- The structured concurrency guarantee prevents leaking tasks by managing their lifetimes, much like ARC manages memory (SRC: src-17 §10:37).
- You can check the cancellation status of the current task from any function, whether it is async or not (SRC: src-17 §11:15).
- `Task.checkCancellation()` throws an error if the current task has been canceled; you can also obtain cancellation status as a Boolean (SRC: src-17 §12:07).
- APIs that may return a partial result on cancellation must clearly state that, otherwise cancellation could trigger a fatal error in callers expecting a complete result (SRC: src-17 §12:27).
- async-let works well when there is a fixed amount of concurrency available; it is scoped like a variable binding and child tasks must complete before the next loop iteration begins (SRC: src-17 §13:03).
- For dynamic numbers of concurrent tasks (e.g. one per item in a runtime-sized array), the right tool is a task group (SRC: src-17 §13:34).
- Tasks added to a group cannot outlive the scope of the block in which the group is defined (SRC: src-17 §14:08).
- You create child tasks in a group by invoking its `async` method; once added, child tasks begin executing immediately and in any order (SRC: src-17 §14:21).
- When the group object goes out of scope, completion of all tasks within it will be implicitly awaited (a consequence of the task tree rule) (SRC: src-17 §14:31).
- async-let and task groups compose: you can use async-let within group tasks, or task groups within async-let tasks (SRC: src-17 §14:55).
- The compiler statically prevents data races: the work a task performs is inside a `@Sendable` closure, which restricts capturing mutable variables in the lexical context (SRC: src-17 §15:39).
- Captured values must be safe to share — value types like Int and String, actors, or classes that implement their own synchronization (SRC: src-17 §16:05).
- A common pattern to avoid data races is to have each child task return a value so the parent has sole responsibility for processing results (SRC: src-17 §16:30).
- The `for await` loop obtains results from child tasks of a group in order of completion; because the loop runs sequentially the parent can safely add each pair to a dictionary (SRC: src-17 §17:01).
- For a task group, if a child task throws and that error propagates out of the group's block, all tasks in the group are implicitly canceled and then awaited (SRC: src-17 §17:43).
- Difference from async-let: when a task group goes out of scope through a normal exit, cancellation is NOT implicit — this makes it easier to express the fork-join pattern (SRC: src-17 §17:59).
- You can manually cancel all tasks before exiting the group's block using the group's `cancelAll` method (SRC: src-17 §18:17).
- No matter how a task is canceled, cancellation automatically propagates down the tree (SRC: src-17 §18:24).
- Unstructured tasks are needed when there is no parent task (e.g. launching from non-async code) or when the task lifetime does not fit a single scope or function (SRC: src-17 §19:13).
- Use case: starting a task in response to a method call activating an object and canceling it on a different method call deactivating it; common in AppKit/UIKit delegate objects (SRC: src-17 §19:28).
- An unstructured task constructed with `Task { ... }` is scheduled to run on the same actor as the originating scope; control returns immediately to the caller (SRC: src-17 §20:46).
- A directly constructed task inherits the actor (if any), priority, and other traits of the origin task — like a group task or async-let — but its lifetime is unscoped (SRC: src-17 §21:10).
- An unstructured task can be created anywhere; its origin does not need to be async (SRC: src-17 §21:31).
- For unstructured tasks, cancellation and errors do NOT automatically propagate, and the task's result is not implicitly awaited unless explicitly done (SRC: src-17 §21:44).
- The handle returned by `Task { ... }` can be saved (e.g. in a dictionary keyed by row index) and later have `cancel()` called on it (SRC: src-17 §22:12).
- Because a main-actor-bound class's task inherits the main actor, the same dictionary can be safely accessed inside and outside the async task without data races (SRC: src-17 §22:31).
- Detached tasks are unstructured tasks that do NOT inherit actor, priority, or other context; they run with generic defaults but accept optional parameters to control execution (SRC: src-17 §23:36).
- Detached tasks can be launched with a specified priority such as `.background` (SRC: src-17 §24:23).
- A detached task can itself host structured concurrency (e.g. a task group) so cancelling the top-level detached task automatically cancels all child tasks (SRC: src-17 §25:08).
- Child tasks automatically inherit the priority of their parent, so backgrounding the detached parent automatically backgrounds all child tasks (SRC: src-17 §25:23).

## Code examples

```swift
// From src-17 §02:46 (async/await thumbnail fetching)
func fetchThumbnails(for ids: [String]) async throws -> [String: UIImage] {
    var thumbnails: [String: UIImage] = [:]
    for id in ids {
        // ... await processing each thumbnail sequentially
    }
    return thumbnails
}
```

```swift
// From src-17 §07:30 (async-let for two concurrent downloads)
func fetchOneThumbnail(withID id: String) async throws -> UIImage {
    let imageReq = imageRequest(for: id), metadataReq = metadataRequest(for: id)
    async let (data, _) = URLSession.shared.data(for: imageReq)
    async let (metadata, _) = URLSession.shared.data(for: metadataReq)
    let size = parseSize(from: try await metadata)
    let image = try await UIImage(data: data)?.byPreparingThumbnail(ofSize: size)
    guard let result = image else { throw ThumbnailFailedError() }
    return result
}
```

```swift
// From src-17 §12:02 (cooperative cancellation check in a loop)
func fetchThumbnails(for ids: [String]) async throws -> [String: UIImage] {
    var thumbnails: [String: UIImage] = [:]
    for id in ids {
        try Task.checkCancellation()
        thumbnails[id] = try await fetchOneThumbnail(withID: id)
    }
    return thumbnails
}
```

```swift
// From src-17 §16:43 (task group returning tuples to avoid data race)
func fetchThumbnails(for ids: [String]) async throws -> [String: UIImage] {
    var thumbnails: [String: UIImage] = [:]
    try await withThrowingTaskGroup(of: (String, UIImage).self) { group in
        for id in ids {
            group.async {
                return (id, try await fetchOneThumbnail(withID: id))
            }
        }
        // Iterate results in order of completion
        for try await (id, thumbnail) in group {
            thumbnails[id] = thumbnail
        }
    }
    return thumbnails
}
```

```swift
// From src-17 §20:38 (unstructured Task from a delegate method)
func collectionView(_ view: UICollectionView,
                    willDisplay cell: UICollectionViewCell,
                    forItemAt item: IndexPath) {
    let ids = getThumbnailIDs(for: item)
    let thumbnailTask = Task {
        let thumbnails = await fetchThumbnails(for: ids)
        display(thumbnails, in: cell)
    }
    // Save handle to allow later cancellation
}
```

```swift
// From src-17 §24:14 (detached task at background priority)
func fetchThumbnailsAndCache(for ids: [String]) async throws -> [String: UIImage] {
    let thumbnails = try await fetchThumbnails(for: ids)
    Task.detached(priority: .background) {
        writeToLocalCache(thumbnails)
    }
    return thumbnails
}
```

## Caveats and pitfalls

- "This dictionary cannot handle more than one access at a time, and if two child tasks tried to insert thumbnails simultaneously, that could cause a crash or data corruption."
  (SRC: src-17 §15:28)
- "When doing this, you must ensure that your API clearly states that a partial result may be returned. Otherwise, task cancellation could trigger a fatal error for your users because their code requires a complete result even during cancellation."
  (SRC: src-17 §12:27)
- "Cancellation and errors won’t automatically propagate, and the task’s result will not be implicitly awaited unless we take explicit action to do so." (about unstructured tasks)
  (SRC: src-17 §21:44)
- "Marking a task as canceled does not stop the task. It simply informs the task that its results are no longer needed."
  (SRC: src-17 §10:03)

## Related claims worth verifying

- Async/await details — references the "Meet async/await in Swift" session (SRC: src-17 §03:27). Likely needs another source.
- Sendable closures and actor data isolation — references the "Protect mutable state with Swift actors" session (SRC: src-17 §16:22). Likely needs another source.
- AsyncSequence protocol and `for await` over async sequences — references the "Meet AsyncSequence" session (SRC: src-17 §17:23). Likely needs another source.
- Low-level task scheduling and OS integration — references "Swift concurrency: Behind the scenes" (SRC: src-17 §27:13). Likely needs another source.
