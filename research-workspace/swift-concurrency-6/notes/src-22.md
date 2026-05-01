---
id: src-22
url: https://developer.apple.com/videos/play/wwdc2022/110350/
title: Visualize and optimize Swift concurrency
author: Apple — Mike Ash & Harjas Monga
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "Async/await are basic syntactic building blocks for concurrent code. They allow you to create and call functions that can suspend their work in the middle of execution, then resume that work later, without blocking an execution thread."
> (SRC: src-22 §01:14)

> "Tasks are the basic unit of work in concurrent code. Tasks execute concurrent code and manage its state and associated data."
> (SRC: src-22 §01:29)

> "Structured concurrency makes it easy to spawn child tasks to run in parallel and wait for them to complete."
> (SRC: src-22 §01:44)

> "Actors coordinate multiple tasks that need to access shared data. They isolate data from the outside, and allow only one task at a time to manipulate their internal state, avoiding data races from concurrent mutation."
> (SRC: src-22 §01:59)

> "The main Actor is a special Actor which executes all of its work on the main thread."
> (SRC: src-22 §03:31)

> "Continuations are the bridge between Swift concurrency and other forms of async code. A continuation suspends the current task and provides a callback which resumes the task when called."
> (SRC: src-22 §21:35)

## Behaviors and patterns

- Instruments 14 introduces a Swift Concurrency template that captures and visualizes concurrency activity in your app to locate problems and improve performance (SRC: src-22 §02:12).
- The Swift Concurrency template is opened via the Swift Tasks and Swift Actors instruments which provide tools to visualize and optimize concurrency code (SRC: src-22 §04:51).
- Common Swift Concurrency performance problems covered: Main Actor blocking (causes hangs), Actor contention, thread pool exhaustion (reduce parallelism), and continuation misuse (leaks/crashes) (SRC: src-22 §03:02).
- Main Actor blocking occurs when a long-running task runs on the main Actor; the app appears to lock up and become unresponsive (SRC: src-22 §03:26).
- Code on the Main Actor must finish quickly; long work should be moved off into a normal Actor or a detached task, with only small UI-update units remaining on the Main Actor (SRC: src-22 §03:55).
- Top-level Swift Tasks instrument statistics: Running Tasks (executing simultaneously), Alive Tasks (present at a given time), and Total Tasks (cumulative tasks created) (SRC: src-22 §05:15).
- To reduce memory footprint, focus on Alive and Total Tasks statistics; together with Running Tasks they show how well code parallelizes and resource consumption (SRC: src-22 §05:36).
- The Task Forest detail view provides a graphical representation of parent–child relationships between Tasks in structured concurrency code (SRC: src-22 §05:53).
- The Task Summary view shows how much time each Task spends in different states; right-click on a Task to pin a Track of its info to the timeline (SRC: src-22 §06:09).
- A pinned Swift Task track provides four features: a state track, a creation backtrace in the extended detail view, a narrative view giving context (e.g. which Task it is waiting on), and the same pin action so you can pin a child Task, a thread, or a Swift Actor (SRC: src-22 §06:38).
- Profile a project from Xcode by pressing Command-I, which compiles, opens Instruments, and pre-selects the target; then choose the Swift Concurrency template (SRC: src-22 §07:33).
- The process track in a trace shows exactly where a UI hang occurred and how long it lasted (SRC: src-22 §08:24).
- A Running Tasks count of one for most of the trace indicates work is being forced to serialize (SRC: src-22 §08:42).
- Use the Task State summary to find the longest-running Task, pin it to the timeline, then pin the Main Thread to confirm Main Actor blocking (SRC: src-22 §08:55).
- The Task creation backtrace and narrative view together identify where a Task was created (e.g. `compressAllFiles` closure #1) and what it is doing, and the source viewer can be opened by right-clicking a symbol (SRC: src-22 §09:38).
- A `@MainActor`-annotated class causes its tasks to run on the Main Thread, so heavy work in such a class will block the UI (SRC: src-22 §10:24).
- A class cannot be made into its own Actor while still keeping a `@Published` property because that property must be updated from the Main Thread; the resolution is to split state — keep MainActor-isolated state for SwiftUI-observed properties, and move other concurrent-protected state into a separate Actor (SRC: src-22 §10:44).
- Tasks can hop between two actors as needed (e.g. between MainActor and a separate ParallelCompressor actor) (SRC: src-22 §11:38).
- Actors serialize access to shared state: only one task at a time may occupy the Actor; other tasks wait, which negates parallel-computation benefits when many tasks share an Actor (SRC: src-22 §13:22).
- Parallel constructs in Swift concurrency are unstructured tasks, task groups, and `async let`; performing large work on a shared Actor inside these constructs causes serialization (SRC: src-22 §13:38).
- To restore parallelism: divide a task into chunks, only run on the Actor when exclusive access is required, and run other chunks off the Actor so they can execute in parallel (SRC: src-22 §14:16).
- A Task Summary showing time spent in the Enqueued state means many Tasks are waiting for exclusive access to an Actor (SRC: src-22 §14:49).
- Pin the Actor to the timeline to inspect its queue; an Actor Queue blocked by long-running Tasks indicates the Actor is held longer than needed (SRC: src-22 §15:22).
- Fix Actor contention by pulling the heavy function out of Actor isolation into a detached task that only enters the Actor briefly to update mutable state (SRC: src-22 §16:11).
- A nonisolated function on an Actor cannot directly call other isolated functions; mark it `async` and `await` calls to isolated members like `log` (SRC: src-22 §17:43).
- Update Task creation to a detached Task so it doesn't inherit the Actor context; for detached tasks, capture `self` explicitly (SRC: src-22 §18:29).
- After fixing contention, the Swift Actors instrument shows Actor work is brief and the queue size stays small (SRC: src-22 §19:12).

## Code examples

```swift
// From src-22 §22:32
// Correct: continuation resumed exactly once
let result = await withCheckedContinuation { continuation in
    callbackBasedAPI { value in
        continuation.resume(returning: value)
    }
}
```

```swift
// From src-22 §22:58
// BUG: continuation only resumed on success — task suspends forever on failure
let result = await withCheckedContinuation { continuation in
    callbackBasedAPI { value, error in
        if let value = value {
            continuation.resume(returning: value)
        }
        // missing resume on failure path -> task leaks
    }
}
```

```swift
// From src-22 §23:10
// BUG: continuation resumed twice — program will misbehave or crash
let result = await withCheckedContinuation { continuation in
    callbackBasedAPI { value in
        continuation.resume(returning: value)
        continuation.resume(returning: value)
    }
}
```

## Caveats and pitfalls

- "Main Actor blocking can cause your app to hang. Actor contention and thread pool exhaustion hurt performance by reducing parallel execution. Continuation misuse causes leaks or crashes." (SRC: src-22 §03:02)
- "Code running on the main Actor must finish quickly, and either complete its work or move computation off of the main Actor and into the background." (SRC: src-22 §03:55)
- "When multiple tasks attempt to use the same Actor simultaneously, the Actor serializes execution of those tasks. Because of this, we lose the performance benefits of parallel computation." (SRC: src-22 §13:57)
- "Tasks should really only stay on an Actor for as long as needed." (SRC: src-22 §15:33)
- "Swift concurrency requires tasks to make forward progress when they're running." (SRC: src-22 §19:57)
- "It's possible for code within a task to perform a blocking call, such as blocking file or network IO, or acquiring locks, without suspending. This breaks the requirement for tasks to make forward progress." (SRC: src-22 §20:06)
- "When this happens, the task continues to occupy the thread where it's executing, but it isn't actually using a CPU core. Because the pool of threads is limited and some of them are blocked, the concurrency runtime is unable to fully use all CPU cores." (SRC: src-22 §20:20)
- "In extreme cases, when the entire thread pool is occupied by blocked tasks, and they're waiting on something that requires a new task to run on the thread pool, the concurrency runtime can deadlock." (SRC: src-22 §20:41)
- "Be sure to avoid blocking calls in tasks. File and network IO must be performed using async APIs. Avoid waiting on condition variables or semaphores." (SRC: src-22 §20:52)
- "Fine-grained, briefly-held locks are acceptable if necessary, but avoid locks that have a lot of contention or are held for long periods of time." (SRC: src-22 §21:03)
- "If you have code that needs to do these things, move that code outside of the concurrency thread pool — for example, by running it on a Dispatch queue — and bridge it to the concurrency world using continuations." (SRC: src-22 §21:12)
- "Continuation callbacks have a special requirement: they must be called exactly once, no more, no less." (SRC: src-22 §22:14)
- "If the callback is called twice, the program will crash or misbehave. If the callback is never called, the task will leak." (SRC: src-22 §22:32)
- "Always use the withCheckedContinuation API for continuations unless performance is absolutely critical. Checked continuations automatically detect misuse and flag an error." (SRC: src-22 §23:27)
- "When a checked continuation is called twice, the continuation traps. When the continuation is never called at all, a message is printed to the console when the continuation is destroyed warning you that the continuation leaked." (SRC: src-22 §23:40)
- The Swift Concurrency instrument will show a task stuck indefinitely in the continuation state when a continuation is never resumed (SRC: src-22 §23:53).

## Related claims worth verifying

- Priority inversion is a commonly cited concurrency pitfall but is not explicitly named or defined in this talk; the talk covers Main Actor blocking, Actor contention, thread pool exhaustion, and continuation misuse instead (SRC: src-22 §03:02). Likely needs another source.
- Talk references prior session "Swift Concurrency: Behind the Scenes" for runtime internals (SRC: src-22 §24:15). Likely needs another source.
- Talk references "Eliminate data races using Swift Concurrency" for data-race detail (SRC: src-22 §24:22). Likely needs another source.
- Mentions further Instruments features in passing — graphic visualization of structured concurrency, task creation calltrees, and assembly inspection — but does not detail them (SRC: src-22 §24:00). Likely needs another source.
