---
id: src-19
url: https://developer.apple.com/videos/play/wwdc2021/10254/
title: Swift concurrency: Behind the scenes
author: Apple — Rokhini Prabhu & Varun Gandhi
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "We have a lightweight object known as a continuation to track resumption of work."
> (SRC: src-19 §11:34)

> "This list of async frames is the runtime representation of a continuation."
> (SRC: src-19 §17:18)

> "This is the phenomenon we call thread explosion."
> (SRC: src-19 §08:48)

> "We call this process actor hopping."
> (SRC: src-19 §30:49)

> "This is what actor reentrancy means; new work items on an actor can make progress while one or more older work items on it are suspended."
> (SRC: src-19 §35:09)

- Swift concurrency is backed by a new cooperative thread pool that serves as the default executor (SRC: src-19 §20:31).
- An await is an asynchronous wait — it does not block the current thread while waiting for results from the async function (SRC: src-19 §14:07).
- A potential suspension point is the `await` location where a function may be broken up into continuations (SRC: src-19 §18:46).

## Behaviors and patterns

### GCD threading model (contrast)

- In GCD, when work is enqueued, the system brings up a thread to service that work item (SRC: src-19 §05:58).
- A concurrent queue can handle multiple work items at once, so GCD brings up several threads until all CPU cores are saturated (SRC: src-19 §06:08).
- If a thread blocks and there is more work on the concurrent queue, GCD brings up additional threads to drain remaining work items (SRC: src-19 §06:19).
- GCD spawns more threads for two reasons: to keep each core executing work, and because the new thread may help unblock the resource the first thread is waiting on (SRC: src-19 §06:33).
- On a two-core device, GCD first brings up two threads; as threads block on the database queue, more threads are created to keep working (SRC: src-19 §07:22).
- 100 feed updates on a 6-core iPhone can lead to 16x more threads than cores — thread explosion (SRC: src-19 §08:37).

### Costs of thread explosion

- Each blocked thread holds memory: a stack and associated kernel data structures to track the thread (SRC: src-19 §09:13).
- Some blocked threads may be holding locks that running threads need (SRC: src-19 §09:29).
- New thread bringups require a full thread context switch in the CPU (SRC: src-19 §09:48).
- When blocked threads become runnable again, the scheduler must timeshare them on the CPU (SRC: src-19 §10:00).
- With thread explosion, scheduling latencies of timesharing hundreds of threads outweigh the useful work they do, making the CPU run less efficiently (SRC: src-19 §10:17).

### Swift's target execution model

- Swift's goal: only as many threads as CPU cores, and threads cheaply switch between work items when blocked (SRC: src-19 §11:56).
- Threads switch between continuations instead of performing a full thread context switch — only the cost of a function call is paid (SRC: src-19 §11:38).
- Achieving this requires a runtime contract that threads will not block; the language must enable that contract (SRC: src-19 §12:20).
- Two language features uphold the contract: the semantics of `await`, and the runtime's tracking of task dependencies (SRC: src-19 §12:42).

### How async functions work under the hood

- Every thread in a running program has one stack used for function call state (SRC: src-19 §14:46).
- Synchronous calls push a new frame on the stack on entry and pop it on return (SRC: src-19 §14:55).
- Stack frames store local variables that do not need to be available across a suspension point (SRC: src-19 §15:09).
- Async frames are stored on the heap and store information that does need to be available across suspension points (SRC: src-19 §15:53).
- When an async callee starts executing, the topmost stack frame is replaced (rather than pushed) since across-suspension data already lives in async frames (SRC: src-19 §16:30).
- When a function suspends, the thread can be reused to do other useful work instead of being blocked (SRC: src-19 §16:48).
- Because async-frame info lives on the heap, execution can be continued later, possibly on a different thread (SRC: src-19 §17:08).
- Swift continues to use the operating system stack, so both async and nonasync Swift code can efficiently call into C and Objective-C (SRC: src-19 §18:03).
- C and Objective-C code can continue efficiently calling nonasync Swift code (SRC: src-19 §18:12).

### Task dependency tracking

- A function can be broken at an `await` into the async call and the remaining work (the continuation); the continuation can only run after the async function completes — a dependency tracked by the runtime (SRC: src-19 §18:46).
- In a task group, child tasks must complete before the parent can proceed; this dependency is expressed by the scope of the task group (SRC: src-19 §19:14).
- Tasks can only await other tasks known to the Swift runtime — continuations or child tasks (SRC: src-19 §19:38).

### Cooperative thread pool

- The new thread pool only spawns as many threads as there are CPU cores, avoiding overcommitting the system (SRC: src-19 §20:39).
- Unlike GCD's concurrent queues that spawn more threads when items block, Swift threads can always make forward progress (SRC: src-19 §20:48).
- Previously, GCD guidance was one serial queue per subsystem to control concurrency, making concurrency >1 within a subsystem difficult without thread explosion (SRC: src-19 §21:15).

### Actors as a synchronization primitive

- Actors guarantee mutual exclusion: an actor may be executing at most one method call at a time (SRC: src-19 §28:01).
- Serial queue under no contention: calling thread is reused without context switch; under contention: calling thread is blocked (triggers thread explosion) (SRC: src-19 §28:21).
- `dispatch async` is nonblocking, so under contention it does not lead to thread explosion; but with no contention it requests a new thread, leading to excess wakeups and context switches (SRC: src-19 §28:55).
- When calling a method on an actor that is not running, the calling thread can be reused to execute it (SRC: src-19 §29:45).
- If the called actor is already running, the calling function is suspended and the thread picks up other work (SRC: src-19 §29:52).

### Actor hopping

- Actors run on the cooperative thread pool; switching execution from one actor to another is called actor hopping (SRC: src-19 §30:34).
- In the uncontended case, a thread directly hops between actors; the thread does not block, and a different thread is not required (SRC: src-19 §31:10).
- The runtime suspends the work item for the current actor and creates a new work item for the target actor (SRC: src-19 §31:25).
- Under contention, the new actor work item is kept pending; the calling actor is suspended and its thread freed up (SRC: src-19 §31:51).
- After an active item completes, the runtime may run the pending item, resume a different actor, or do other work on the freed-up thread (SRC: src-19 §32:17).

### Actor reentrancy and prioritization

- Dispatch queues execute items in strict first-in, first-out order, which can produce priority inversion (SRC: src-19 §33:36).
- Serial queues mitigate priority inversion by boosting priority of all queued work ahead of high-priority work, but the items still execute before the high-priority one (SRC: src-19 §33:54).
- Actor reentrancy: new work items on an actor can make progress while older items are suspended; mutual exclusion is preserved (one item executing at a time) (SRC: src-19 §35:09).
- Actor items can complete in non-FIFO order (e.g. D2 finishing before D1) (SRC: src-19 §35:25).
- The runtime may move higher-priority items ahead of lower-priority ones in an actor, addressing priority inversion (SRC: src-19 §36:00).

### Main actor characteristics

- The main actor abstracts the main thread, which is disjoint from the cooperative pool, so calls to/from the main actor require a context switch (SRC: src-19 §36:35).
- Each loop iteration that hops main actor → database actor → main actor requires at least two context switches (SRC: src-19 §37:19).
- Frequent hopping on/off the main actor accumulates context-switch overhead (SRC: src-19 §37:43).
- Mitigation: batch work on the main actor by pushing loops into methods that process arrays instead of one value at a time (SRC: src-19 §38:01).

## Code examples

```swift
// From src-19 §13:18 — task group rewrite of news feed updates
await withThrowingTaskGroup(of: ParsedFeed.self) { group in
    for feed in feedsToUpdate {
        group.async {
            let data = try await URLSession.shared.data(from: feed.url)
            let articles = try deserializeArticles(data: data)
            await updateDatabase(with: articles, for: feed)
        }
    }
}
```

```swift
// From src-19 §15:19 — async function with one suspension point
extension Feed {
    func add(_ newArticles: [Article]) async {
        for article in newArticles {
            let id = await save(article)
            articleIDs.append(id)
        }
    }
}
```

```swift
// From src-19 §37:08 — main actor hopping per loop iteration
@MainActor func updateArticles() async {
    let articles = await db.loadArticles()
    for article in articles {
        await updateUI(for: article)
    }
}
```

## Caveats and pitfalls

- Only adopt Swift concurrency where the cost of introducing concurrency outweighs the cost of managing it — additional memory allocations and runtime logic apply (SRC: src-19 §22:20).
- Spawning a child task simply to read from user defaults may not benefit, because the useful work is diminished by task creation/management cost (SRC: src-19 §22:43).
- Profile with Instruments system trace to understand performance characteristics as you adopt Swift concurrency (SRC: src-19 §23:02).
- "Swift makes no guarantee that the thread which executed the code before the await is the same thread which will pick up the continuation as well." (SRC: src-19 §23:18)
- "You should be careful not to hold locks across an await." (SRC: src-19 §23:39)
- Thread-specific data is not preserved across an await; revisit any thread-locality assumptions (SRC: src-19 §23:44).
- Adopters must continue to maintain the runtime contract of forward progress so the cooperative pool functions optimally (SRC: src-19 §24:28).
- Swift's primitives (`await`, actors, task groups) make dependencies known at compile time, so the compiler enforces the contract (SRC: src-19 §24:51).
- `os_unfair_lock` and `NSLock` are safe for tight, well-known critical sections in synchronous code because the holder makes forward progress; but there is no compiler help, so correct usage is the developer's responsibility (SRC: src-19 §25:07).
- "Primitives like semaphores and condition variables are unsafe to use with Swift concurrency." (SRC: src-19 §25:58)
- Semaphores/condvars hide dependency information from the runtime, so the runtime cannot make correct scheduling decisions (SRC: src-19 §26:06).
- "Do not use primitives that create unstructured tasks and then retroactively introduce a dependency across task boundaries by using a semaphore or an unsafe primitive." (SRC: src-19 §26:23)
- A thread can block indefinitely on a semaphore, violating the forward-progress contract (SRC: src-19 §26:36).
- Set a debug environment variable in Xcode's Run Arguments to run under a modified runtime that enforces forward-progress invariants; hung cooperative-pool threads indicate unsafe blocking primitives (SRC: src-19 §26:51).
- Hops between cooperative-pool actors are fast, but main-actor hops require thread context switches and need care (SRC: src-19 §38:25).

## Related claims worth verifying

- The specific environment variable name used to enable the modified debug runtime is shown on screen but not spoken in the transcript (SRC: src-19 §26:58). Likely needs another source.
- Exact mechanism for the runtime moving higher-priority items "to the front of the queue" inside an actor (SRC: src-19 §36:00). Likely needs another source.
