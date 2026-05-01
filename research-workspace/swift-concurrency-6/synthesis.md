---
topic: Swift concurrency, Swift 6.2 approachable concurrency, and migrating from Swift 5 to 6
slug: swift-concurrency-6
generated_at: 2026-05-01
note_count: 56
gap_count: 0
---

## Overview

Swift's concurrency model "provides a standard set of language tools and techniques for concurrent programming" (SRC: src-2 §Overview), built on async functions, tasks, and actors (SRC: src-1 §Concurrency). The Swift 6 language mode introduces compile-time data-race safety checking: "With the Swift 6 language mode, the compiler can now guarantee that concurrent programs are free of data races" (SRC: src-7 §Overview), and "By default, Swift 6 enables full data race safety checking" (SRC: src-9 §Enable data-race safety checking). The Swift 6 language mode is opt-in on a per-target basis (SRC: src-7 §Overview) (SRC: src-3 §Decide when to upgrade to strict checking). Swift 6.2 introduces "Approachable Concurrency", described as a set of changes "designed to reduce boilerplate and let you write safe concurrent code more naturally" (SRC: src-11 §Approachable Concurrency), including the new option to isolate code to the main actor by default (SRC: src-11 §Single-threaded by default), the new behavior that `nonisolated async` functions run on the caller's actor (SRC: src-11 §Intuitive async functions), and the new `@concurrent` attribute (SRC: src-11 §Opting into concurrency). Migration is intended to be incremental: enable strict concurrency checking under Swift 5, fix diagnostics, switch to Swift 6 mode, then optionally enable Swift 6.2 approachability features (SRC: src-8 §Strategy) (SRC: src-38 §Incrementally migrating your Xcode Projects and packages to Swift 6) (SRC: src-24 §Migrate your app to Swift 6).

## Key concepts

### async and await

> "An *asynchronous function* or *asynchronous method* is a special kind of function or method that can be suspended while it's partway through execution."
> (SRC: src-6 §Defining and Calling Asynchronous Functions)

> "Just like 'try' is needed to call functions that are marked 'throws,' 'await' is needed to call functions that are marked 'async.'"
> (SRC: src-16 §09:59)

To indicate that a function is asynchronous, write the `async` keyword in its declaration after its parameters; for a function that returns a value, write `async` before the return arrow `->` (SRC: src-6 §Defining and Calling Asynchronous Functions). For a function that is both asynchronous and throwing, write `async` before `throws` (SRC: src-6 §Defining and Calling Asynchronous Functions). When calling an asynchronous method, execution suspends until that method returns; you write `await` in front of the call to mark the possible suspension point (SRC: src-6 §Defining and Calling Asynchronous Functions). The `await` keyword "marks a suspension point that allows an async function to execute" (SRC: src-47 §`await`). Inside an asynchronous method, the flow of execution can be suspended only when you call another asynchronous method — suspension is never implicit or preemptive — so every possible suspension point is marked with `await` (SRC: src-6 §Defining and Calling Asynchronous Functions). Marking suspension points with `await` is also called "yielding the thread", because Swift suspends execution on the current thread and runs other code on it (SRC: src-6 §Defining and Calling Asynchronous Functions). If an expression has multiple async function calls in it, you only need to write `await` once, just like you only need one `try` for an expression with multiple throwing function calls (SRC: src-16 §10:06). When dealing with an async expression that throws, put `try` before `await` (SRC: src-16 §10:22).

When an async function suspends, it gives control of the thread to the system rather than back to its caller; the system is then free to use the thread for other work (SRC: src-16 §16:31). An async function may suspend and resume any number of times, or not at all (SRC: src-16 §17:01). An async function may resume onto an entirely different thread than the one it suspended on (SRC: src-16 §19:49). "Swift makes no guarantee that the thread which executed the code before the await is the same thread which will pick up the continuation as well" (SRC: src-19 §23:18). Asynchronous functions can be called only from the body of an asynchronous function/method/property, the static `main()` method of a `@main` type, or an unstructured child task (SRC: src-6 §Defining and Calling Asynchronous Functions). "There's no safe way to wrap asynchronous code so you can call it from synchronous code and wait for the result. The Swift standard library intentionally omits this unsafe functionality" (SRC: src-6 §Defining and Calling Asynchronous Functions).

### Task

> "A unit of asynchronous work."
> (SRC: src-5 §Task)

> "A task is the basic unit of concurrency in the system. Every asynchronous function is executing in a task. In other words, a _task_ is to _asynchronous functions_, what a _thread_ is to _synchronous functions_."
> (SRC: src-59 §Tasks)

> "When you create an instance of `Task`, you provide a closure that contains the work for that task to perform. Tasks can start running immediately after creation; you don't explicitly start or schedule them."
> (SRC: src-5 §Overview)

`Task` is declared as `struct Task<Success: Sendable, Failure: Error>: Equatable, Hashable, Sendable` (SRC: src-59 §The Task type). A task can be in one of three states: suspended (schedulable or waiting), running, or completed (SRC: src-59 §Tasks). Tasks serve three high-level purposes: carrying scheduling info such as priority, serving as a handle for cancellation/queries/manipulation, and carrying user-provided task-local data (SRC: src-59 §Tasks). It is not a programming error to discard a reference to a task without waiting for it to finish or canceling it; a task runs regardless of whether you keep a reference to it (SRC: src-5 §Overview). Discarding the reference gives up the ability to wait for that task's result or cancel it (SRC: src-5 §Overview). The `Task` initializer is `@discardableResult` because the task immediately executes and runs to completion even if the handle is unused (SRC: src-59 §Unstructured tasks).

### Structured concurrency, child tasks, async let, TaskGroup

> "Structured concurrency solves this by asking programmers to organize their use of concurrency into high-level tasks and their child component tasks. These tasks become the primary units of concurrency, rather than lower-level concepts like threads."
> (SRC: src-59 §Structured concurrency)

> "Because of the explicit relationship between tasks and task groups, this approach is called *structured concurrency*."
> (SRC: src-6 §Tasks and Task Groups)

> "An asynchronous function can create a child task.  Child tasks inherit some of the structure of their parent task, including its priority, but can run concurrently with it.  However, this concurrency is bounded: a function that creates a child task must wait for it to end before returning."
> (SRC: src-59 §Child tasks)

> "A *task group* defines a scope in which one can create new child tasks programmatically. As with all child tasks, the child tasks within the task group scope must complete when the scope exits, and will be implicitly cancelled first if the scope exits with a thrown error."
> (SRC: src-59 §Task groups and child tasks)

> "Structured tasks are created using 'async let' and task groups, while unstructured tasks are created using Task and Task.detached."
> (SRC: src-23 §01:28)

> "Structured tasks live to the end of the scope where they are declared, like local variables, and are automatically cancelled when they go out of scope, making it clear how long the task will live."
> (SRC: src-23 §01:37)

To call an asynchronous function and let it run in parallel, write `async` in front of `let` when defining a constant, then write `await` each time you use the constant (SRC: src-6 §Calling Asynchronous Functions in Parallel). With `async let`, calls start without waiting for the previous one to complete; if there are enough system resources, they can run at the same time (SRC: src-6 §Calling Asynchronous Functions in Parallel). For a fixed amount of concurrency, async-let is scoped like a variable binding and child tasks must complete before the next loop iteration begins (SRC: src-17 §13:03). For dynamic numbers of concurrent tasks, the right tool is a task group (SRC: src-17 §13:34). Task groups are created using `withTaskGroup` (or `withThrowingTaskGroup` for throwing variants) in any asynchronous context (SRC: src-59 §Task Groups) (SRC: src-6 §Tasks and Task Groups). Once added, child tasks begin executing immediately and in any order (SRC: src-17 §14:21). When the group object goes out of scope, completion of all tasks within it will be implicitly awaited (SRC: src-17 §14:31). Tasks are arranged in a hierarchy: each task in a task group has the same parent task, and each task can have child tasks (SRC: src-6 §Tasks and Task Groups). The parent-child hierarchy of tasks forms a tree called the task tree (SRC: src-23 §03:19).

Task tree rule: a parent task can only finish its work if all of its child tasks have finished, even in the face of abnormal control-flow (SRC: src-17 §09:19). If an awaited child task throws, Swift automatically marks any unawaited sibling tasks as canceled and awaits them before exiting the function (SRC: src-17 §09:53). `addTask` always succeeds in adding a child task — even if the group/task has already been cancelled, in which case the new child starts in the cancelled state (SRC: src-59 §Creating TaskGroup child tasks). `addTaskUnlessCancelled` returns `Bool`: `true` if the task was created, `false` if the group was cancelled and no task was added (SRC: src-59 §Creating TaskGroup child tasks). `group.next()` returns child task results in completion order (not submission order); returns `nil` when the group is empty (SRC: src-59 §Querying tasks in the group). `TaskGroup` and `ThrowingTaskGroup` conform to `AsyncSequence`, enabling `for await result in group` (SRC: src-59 §Querying tasks in the group) (SRC: src-26 §28:33). `withDiscardingTaskGroup` (Swift 5.9) does not hold onto the results of completed child tasks; resources are freed immediately and any thrown error from a child cancels remaining tasks automatically (SRC: src-23 §12:23) (SRC: src-23 §12:48).

### Unstructured tasks and detached tasks

> "Unlike tasks that are part of a task group, an *unstructured task* doesn't have a parent task. You have complete flexibility to manage unstructured tasks in whatever way your program needs, but you're also completely responsible for their correctness."
> (SRC: src-6 §Unstructured Concurrency)

> "A *detached task* is an unstructured task that is independent of the context in which it is created, meaning that it does not inherit priority, task-local values, or the actor context. A new detached task can be created with the  `Task.detached` function"
> (SRC: src-59 §Detached tasks)

Calling the `Task` initializer creates an unstructured task that defaults to running with the same actor isolation, priority, and task-local state as the current task (SRC: src-6 §Unstructured Concurrency). The `Task` initializer inherits priority, task-local values, and actor isolation from the calling context (SRC: src-59 §Context inheritance). Calling `Task.detached(name:priority:operation:)` creates a detached task that defaults to running without any actor isolation and doesn't inherit the current task's priority or task-local state (SRC: src-6 §Unstructured Concurrency) (SRC: src-59 §Detached tasks). Unstructured tasks are needed when there is no parent task (e.g. launching from non-async code) or when the task lifetime does not fit a single scope or function (SRC: src-17 §19:13). For unstructured tasks, cancellation and errors do not automatically propagate, and the task's result is not implicitly awaited unless explicitly done (SRC: src-17 §21:44).

### Cancellation

> "Tasks include a shared mechanism for indicating cancellation, but not a shared implementation for how to handle cancellation."
> (SRC: src-5 §Task Cancellation)

> "It's the responsibility of the code running as part of the task to check for cancellation whenever stopping is appropriate."
> (SRC: src-5 §Task Cancellation)

> "task cancellation in Swift is cooperative. Your code must check for cancellation explicitly and wind down execution in whatever way is appropriate."
> (SRC: src-17 §11:04)

> "Marking a task as canceled does not stop the task. It simply informs the task that its results are no longer needed."
> (SRC: src-17 §10:03)

A task can detect cancellation by calling the `Task.checkCancellation()` type method (which throws `CancellationError` if canceled) or by reading the `Task.isCancelled` type property (which lets you perform clean-up) (SRC: src-6 §Task Cancellation) (SRC: src-23 §05:00). Cancellation is a purely Boolean state; there is no way to include additional information like the reason for cancellation (SRC: src-5 §Task Cancellation). Responding to cancellation usually means throwing an error like `CancellationError`, returning `nil` or an empty collection, or returning the partially completed work (SRC: src-6 §Task Cancellation). Cancelling the parent task results in the cancellation of all child tasks (SRC: src-23 §04:26). When a task is canceled, all subtasks that are descendants of that task are automatically canceled too (SRC: src-17 §10:11). For work that needs immediate notification of cancellation, use `Task.withTaskCancellationHandler(operation:onCancel:isolation:)`; cancellation remains cooperative (SRC: src-6 §Task Cancellation). The cancellation handler runs immediately, so any state shared between the handler and the main body is shared mutable state that runs concurrently and must be protected (SRC: src-23 §07:16). A task group can be cancelled in three ways: an error thrown out of the `withTaskGroup` body; the task running the group is cancelled; or `cancelAll()` is invoked. In all cases, all tasks become cancelled and any new tasks start out cancelled (SRC: src-59 §Task group cancellation).

### Sendable

> "A thread-safe type whose values can be shared across arbitrary concurrent contexts without introducing a risk of data races."
> (SRC: src-4 §Sendable)

> "A type that can be shared from one concurrency domain to another is known as a *sendable* type."
> (SRC: src-6 §Sendable Types)

> "Sendable
> - Type: Protocol
> - Usage: A marker protocol that indicates a type can be safely used from any isolation, including none at all
> - Introduced: SE-0302 Sendable and `@Sendable` closures"
> (SRC: src-47 §`Sendable`)

`Sendable` values may have no shared mutable state, or may protect that state with a lock or by forcing access to a specific actor (SRC: src-4 §Overview). The following can be marked sendable: value types; reference types with no mutable storage; reference types that internally manage access to their state; functions and closures (via `@Sendable`) (SRC: src-4 §Overview). The `Sendable` protocol has no required methods or properties, but has semantic requirements enforced at compile time (SRC: src-4 §Overview). Conformance to `Sendable` must be declared in the same file as the type's declaration (SRC: src-4 §Overview).

For an enumeration or structure to satisfy `Sendable`, it must have only sendable members and associated values (SRC: src-4 §Sendable Structures and Enumerations). Frozen structures and enumerations that meet the requirements implicitly conform to `Sendable` (SRC: src-4 §Sendable Structures and Enumerations). Structures and enumerations that aren't public and aren't marked `@usableFromInline` implicitly conform to `Sendable` when they meet the requirements (SRC: src-4 §Sendable Structures and Enumerations). All actor types implicitly conform to `Sendable` because actors ensure all access to their mutable state is performed sequentially (SRC: src-4 §Sendable Actors). For a class to satisfy `Sendable` it must: be marked `final`; contain only stored properties that are immutable and sendable; have no superclass or have `NSObject` as the superclass (SRC: src-4 §Sendable Classes). Classes marked `@MainActor` are implicitly sendable because the main actor coordinates all access to its state; such classes can have stored properties that are mutable and nonsendable (SRC: src-4 §Sendable Classes). "Many value types consist entirely of `Sendable` properties. The compiler will treat types like this as implicitly `Sendable`, but _only_ when they are non-public" (SRC: src-56 §Implicitly-Sendable Types). "A `Sendable` conformance is part of a type's public API contract, which is up to you to declare" (SRC: src-56 §Implicitly-Sendable Types).

### @Sendable closures

> "@Sendable
> - Type: Attribute
> - Usage: Functions cannot conform to protocols, so an attribute is required to express the same concept
> - Introduced: SE-0302 Sendable and `@Sendable` closures"
> (SRC: src-47 §`@Sendable`)

Sendable functions and closures are marked with the `@Sendable` attribute rather than conforming to the protocol (SRC: src-4 §Sendable Functions and Closures). Any values captured by a sendable function or closure must be sendable (SRC: src-4 §Sendable Functions and Closures). Sendable closures must use only by-value captures, and the captured values must be of a sendable type (SRC: src-4 §Sendable Functions and Closures). In a context that expects a sendable closure, a closure that meets the requirements implicitly conforms to `Sendable` — for example, in a call to `Task.detached(priority:operation:)` (SRC: src-4 §Sendable Functions and Closures). The closure passed to `Task { ... }` is inferred to be a Sendable closure; this can be written explicitly with `@Sendable` (SRC: src-21 §08:51). A Sendable closure cannot capture a mutable local variable; anything captured must be Sendable; a synchronous Sendable closure cannot be actor-isolated (SRC: src-18 §21:37). A `@Sendable` closure is always non-isolated; therefore actor-isolated declarations must be accessed asynchronously from within a `@Sendable` closure (SRC: src-60 §Closures).

### @unchecked Sendable

`@unchecked Sendable` declares conformance without compiler enforcement; the programmer is responsible for correctness (e.g., guarding state with a lock or queue) (SRC: src-4 §Overview). "You are responsible for the correctness of unchecked sendable types, for example, by protecting all access to its state with a lock or a queue" (SRC: src-4 §Overview). `@unchecked Sendable` also disables the rule that conformance must be in the same file as the type's declaration (SRC: src-4 §Overview). A reference type that does its own internal synchronization (e.g., uses a lock consistently) is conceptually Sendable but the compiler cannot reason about it; use `@unchecked Sendable` to disable the compiler's checking (SRC: src-21 §07:53). "Be careful with this, because smuggling mutable state through @unchecked Sendable undermines the data race safety guarantees Swift is providing" (SRC: src-21 §08:12). A type already doing manual synchronization can be marked `@unchecked Sendable` to express this to the compiler (SRC: src-56 §Manual Synchronization).

### Region-based isolation and `sending` (SE-0414, SE-0430)

> "Region-Based Isolation
> - Type: concept
> - Usage: Allows the compiler to relax `Sendable` checking in specific circumstances
> - Introduced: SE-0414 Region-based Isolation"
> (SRC: src-47 §Region-Based Isolation)

> "An *isolation region* is a set of non-`Sendable` values that can only be aliased or reachable from values that are within the isolation region. An isolation region can be associated with a specific *isolation domain* associated with a task, protected by an actor instance or a global actor, or disconnected from any specific isolation domain."
> (SRC: src-57 §Isolation Regions — Definitions)

> "We propose loosening these rules by introducing a new control flow sensitive diagnostic that determines whether a non-`Sendable` value can safely be transferred over an isolation boundary. This is done by introducing the concept of *isolation regions* that allows the compiler to reason conservatively if two values can affect each other."
> (SRC: src-57 §Introduction)

SE-0414 ships in Swift 6.0 with upcoming feature flag `RegionBasedIsolation` (SRC: src-57 §Header). The new control-flow-sensitive diagnostic permits transferring non-`Sendable` values across isolation boundaries, then errors at use-sites of values that have already been transferred (SRC: src-57 §Proposed solution). After transfer, any value statically proven not to reference the transferred value can still be used safely; this is proven via isolation regions (SRC: src-57 §Proposed solution). Every non-`Sendable` value belongs to one of: actor-isolated region, task-isolated region, or disconnected (SRC: src-57 §Transferring Values and Isolation Regions). A *disconnected isolation region* is a region that consists only of non-`Sendable` values and is not associated with a specific isolation domain; a value in a disconnected region can be transferred to another isolation domain as long as the value is used uniquely by said isolation domain (SRC: src-57 §Disconnected Isolation Regions). Region rules are conservative; conservative control-flow merging may reject programs that are in fact safe, but only over-rejects — never accepts unsafe code (SRC: src-57 §Control Flow). "Region-Based Isolation can really only work within the scope of a single function body" (SRC: src-47 §Region-Based Isolation).

> "sending
> - Type: Keyword
> - Usage: Express the concurrent usage of parameters and return values into the type system
> - Introduced: SE-0430 `sending` parameter and result values"
> (SRC: src-47 §`sending`)

The compiler will permit non-`Sendable` values to cross an isolation boundary if it can prove it can be done safely; functions that explicitly state they require this (via `sending`) can use the values within their implementations with less restrictions (SRC: src-56 §Sending Argument).

### Actor

> "An actor is a reference type that protects access to its mutable state, and is introduced with the keyword `actor`"
> (SRC: src-60 §Proposed solution > Actors)

> "actor
> - Type: Keyword
> - Usage: Defines a new reference type that protects mutable state
> - Introduced: SE-0306 Actors"
> (SRC: src-47 §`actor`)

> "Actors are a synchronization mechanism for shared mutable state."
> (SRC: src-18 §04:43)

Actors are a new kind of type in Swift; they can have properties, methods, initializers, subscripts, conform to protocols, and be augmented with extensions (SRC: src-18 §05:22). Like classes they are reference types because the purpose of actors is to express shared mutable state (SRC: src-18 §05:22). Unlike classes, actors do not support inheritance, and therefore do not have features such as `required`/`convenience` initializers, overriding, `class` members, or `open`/`final` (SRC: src-60 §Detailed design > Actors). Introduce an actor with the `actor` keyword followed by its definition in braces; instances are created with the same initializer syntax as structures and classes (SRC: src-6 §Actors). Every actor type implicitly conforms to the `Sendable` protocol (SRC: src-60 §Cross-actor references and Sendable types) (SRC: src-21 §12:11). All actor types implicitly conform to a new protocol, `Actor`: `protocol Actor : AnyObject, Sendable { }` (SRC: src-60 §Proposed solution > Protocol conformances).

### Actor isolation and cross-actor references

> "Actor isolation is how actors protect their mutable state. For actors, the primary mechanism for this protection is by only allowing their stored instance properties to be accessed directly on `self`."
> (SRC: src-60 §Proposed solution > Actor isolation)

> "All declarations on an instance of an actor, including stored and computed instance properties (like `balance`), instance methods (like `transfer(amount:to:)`), and instance subscripts, are all actor-isolated by default."
> (SRC: src-60 §Proposed solution > Actor isolation)

> "A reference to an actor-isolated declaration from outside that actor is called a *cross-actor reference*."
> (SRC: src-60 §Proposed solution > Actor isolation)

> "Whenever you read or modify a piece of data, Swift ensures that no other code is modifying it concurrently. This guarantee is called *data isolation*."
> (SRC: src-6 §Isolation)

When you access a property or method of an actor from outside, you use `await` to mark the potential suspension point (SRC: src-6 §Actors). Code that's part of the actor doesn't write `await` when accessing the actor's properties (SRC: src-6 §Actors). Code outside the actor that tries to access an actor's properties directly (without `await`) produces a compile-time error (SRC: src-6 §Actors). Cross-actor references to an actor property are permitted as an asynchronous call so long as they are read-only accesses; cross-actor property mutations are not permitted (SRC: src-60 §Proposed solution > Actor isolation). Cross-actor `inout` operations cannot be reasonably supported because there would be an implicit suspension point between the "get" and the "set" (SRC: src-60 §Proposed solution > Actor isolation). All cross-actor references can only involve types that conform to `Sendable` (SRC: src-60 §Cross-actor references and Sendable types). At the implementation level, each actor instance contains its own serial executor; the default serial executor runs partial tasks one-at-a-time. Unlike a serial DispatchQueue, tasks awaiting an actor are not guaranteed to be run in the same order they originally awaited that actor; the runtime considers task priority to avoid priority inversions (SRC: src-60 §Proposed solution > Actor isolation, Implementation note).

### nonisolated and isolated

> "nonisolated
> - Type: keyword
> - Usage: Explicitly turn off actor isolation for a declaration
> - Introduced: SE-0313 Improved control over actor isolation"
> (SRC: src-47 §`nonisolated`)

> "Nonisolated means that this method is treated as being outside the actor, even though it is, syntactically, described on the actor."
> (SRC: src-18 §14:46)

> "Something that does not require the protection of an actor is `nonisolated`."
> (SRC: src-50 §Nonisolated protocols)

> "isolated
> - Type: keyword
> - Usage: Defines static isolation via a parameter of a function
> - Introduced: SE-0313 Improved control over actor isolation"
> (SRC: src-47 §`isolated`)

`nonisolated` methods cannot reference mutable state on the actor; they can reference immutable state (e.g. an ID number), but accessing mutable state produces an error (SRC: src-18 §15:02). `nonisolated` does not turn off compiler protection; the compiler still prevents mistakes (SRC: src-45 §Non-isolated is unsafe). The compiler will check that the `nonisolated` claim is true — accessing actor state from a nonisolated function is a compile error (SRC: src-20 §38:41). SE-0449 (Swift 6.1) makes `nonisolated` usable on any declaration including extensions and inheritance clauses (SRC: src-49 §Allow nonisolated to prevent global actor inference) (SRC: src-48 §Another option). `nonisolated` on a type is a feature introduced in Swift 6.1; when applied, all of the type's properties and methods are automatically nonisolated (SRC: src-26 §13:49).

### Actor reentrancy

> "Actor-isolated functions are reentrant. When an actor-isolated function suspends, reentrancy allows other work to execute on the actor before the original actor-isolated function resumes, which we refer to as *interleaving*."
> (SRC: src-60 §Proposed solution > Actor reentrancy)

> "Interleaving executions still respect the actor's 'single-threaded illusion', i.e., no two functions will ever execute *concurrently* on any given actor. However they may *interleave* at suspension points."
> (SRC: src-60 §"Interleaving" execution with reentrant actors)

> "Actor reentrancy prevents deadlocks and guarantees forward progress, but it requires you to check your assumptions across each await."
> (SRC: src-18 §12:08)

> "This is what actor reentrancy means; new work items on an actor can make progress while one or more older work items on it are suspended."
> (SRC: src-19 §35:09)

Carrying assumptions about state across an `await` can lead to bugs even without low-level data races (e.g. cache being repopulated by another concurrent task during a download) (SRC: src-18 §10:18). The easiest way to avoid breaking invariants across an `await` is to encapsulate state updates in synchronous actor functions; synchronous code in an actor provides a critical section (SRC: src-60 §"Interleaving" execution with reentrant actors). Actor items can complete in non-FIFO order (SRC: src-19 §35:25). The runtime may move higher-priority items ahead of lower-priority ones in an actor, addressing priority inversion (SRC: src-19 §36:00). Actors execute the highest-priority work first; this eliminates priority inversions and is a significant difference from serial Dispatch queues, which execute strictly FIFO (SRC: src-21 §23:02). "Actors are not queues" (SRC: src-45 §Actors are FIFO).

### Main actor and global actors

> "The main actor is a global singleton instance of the MainActor type."
> (SRC: src-6 §Global Actors)

> "An actor is an object that protects access to mutable data by forcing code to take turns accessing that data."
> (SRC: src-6 §The Main Actor)

> "@MainActor
> - Type: annotation
> - Usage: The global actor annotation for the `MainActor` type
> - Introduced: SE-0316 Global actors"
> (SRC: src-47 §`@MainActor`)

In an app, the main actor protects all of the data used to show the UI; it takes turns rendering the UI, handling UI events, and running code that queries or updates the UI (SRC: src-6 §The Main Actor). The main actor is closely related to but not the same as the main thread; the main actor has private mutable state, and the main thread serializes access to that state — when you run code on the main actor, Swift executes it on the main thread (SRC: src-6 §The Main Actor). To ensure a function always runs on the main actor, mark it with the `@MainActor` attribute; from main-actor code you can call it synchronously, but from non-main-actor code you must `await` it (SRC: src-6 §The Main Actor). You can write `@MainActor` on a structure, class, or enumeration to ensure all methods and property access run on the main actor (SRC: src-6 §The Main Actor). The main actor differs from a normal actor in two important ways: it performs all of its synchronization through the main dispatch queue, and code/data that needs to be on the main thread is scattered across SwiftUI/AppKit/UIKit, system frameworks, and UI-facing parts of data models (SRC: src-18 §25:10). From a runtime perspective, the main actor is interchangeable with using `DispatchQueue.main` (SRC: src-18 §25:16). The main actor abstracts the main thread, which is disjoint from the cooperative pool, so calls to/from the main actor require a context switch (SRC: src-19 §36:35).

A normal actor can have multiple instances each providing independent isolation; `MainActor` is a singleton, so the type alone identifies the actor and main-actor isolation can be marked using just an attribute (SRC: src-6 §Global Actors). You can define your own singleton global actors using the `@globalActor` attribute (SRC: src-6 §Global Actors) (SRC: src-47 §`@globalActor`).

### Continuations and bridging

> "Continuations
> - Type: Type
> - Usage: Makes it possible to wrap up callback-based code so it can be used with `await`
> - Introduced: SE-0300 Continuations for interfacing async tasks with synchronous code"
> (SRC: src-47 §Continuations)

> "Continuations are the bridge between Swift concurrency and other forms of async code. A continuation suspends the current task and provides a callback which resumes the task when called."
> (SRC: src-22 §21:35)

> "This pattern comes up all the time, and it has a name: a continuation."
> (SRC: src-16 §28:53)

`withCheckedThrowingContinuation` lifts completion blocks with errors up to throwing async Swift functions; `withCheckedContinuation` is its non-throwing counterpart (SRC: src-16 §29:47). Pattern: wrap a completion-handler-based call inside `withCheckedThrowingContinuation` and call `continuation.resume(...)` with the result inside the completion handler (SRC: src-16 §29:47). For event-driven/delegate APIs, the continuation can be stored as state, used to resume later, then nilled out so it isn't called more than once (SRC: src-16 §31:55). When an SDK call still requires a completion handler (e.g. `HKAnchoredObjectQuery`'s `resultsHandler`), use `withCheckedThrowingContinuation` to bridge it; resume the continuation with the result or with a thrown error (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods).

### AsyncSequence and AsyncStream

> "AsyncSequence
> - Type: Protocol
> - Usage: A series of value that are produced over time
> - Introduced: SE-0298 Async/Await: Sequences"
> (SRC: src-47 §`AsyncSequence`)

> "An async sequence is just like a normal sequence except that it vends its elements asynchronously. So fetching the next item must be marked with the await keyword, indicating that it's async."
> (SRC: src-16 §14:20)

An asynchronous sequence lets you wait for one element of a collection at a time using `for`-`await`-`in`; the loop potentially suspends at the beginning of each iteration while waiting for the next element (SRC: src-6 §Asynchronous Sequences). You can use your own types in `for`-`await`-`in` by adding conformance to the `AsyncSequence` protocol (SRC: src-6 §Asynchronous Sequences). Use tasks (which run beginning-to-end) and `AsyncStream` (which can be shared with multiple producers, iterated with `for-await-in`) to order events (SRC: src-21 §23:38).

### Strict concurrency checking (SE-0337)

> "Strict concurrency checking: Missing `Sendable` conformances or global-actor annotations are diagnosed. In Swift 6, these will generally be errors; in Swift 5 mode and with nominal declarations visible via `@preconcurrency import` (defined below), these diagnostics will be warnings."
> (SRC: src-58 §Concurrency checking modes)

> "Minimal concurrency checking: Missing `Sendable` conformances or global-actor annotations are diagnosed as warnings; on nominal declarations, `@preconcurrency` (defined below) has special effects in this mode which suppress many diagnostics."
> (SRC: src-58 §Concurrency checking modes)

SE-0337 is implemented in Swift 5.6 with the `StrictConcurrency` upcoming feature flag implemented in Swift 6.0 and enabled in Swift 6 language mode (SRC: src-58 §Header). Top-level scope concurrency mode is Strict when the module is compiled in Swift 6 mode or later, OR the `-warn-concurrency` flag is used with an earlier language mode, OR the file being parsed is a module interface; otherwise it is Minimal (SRC: src-58 §Concurrency checking modes). Imported C declarations belong to a scope with Minimal concurrency checking (SRC: src-58 §Concurrency checking modes). Objective-C declarations are always imported as though they were annotated with `@preconcurrency` (SRC: src-58 §@preconcurrency attribute on nominal declarations).

Swift 5.7 introduced a build setting to specify how strictly the compiler checks for Sendability (SRC: src-21 §24:33). The article "What's New and How to Migrate" describes the three levels of the Strict Concurrency Checking build setting: "Minimal: Enforce Sendable constraints only where they have been explicitly adopted and perform actor-isolation checking wherever code has adopted concurrency"; "Targeted: Enforce Sendable constraints and perform actor-isolation checking wherever code has adopted concurrency, including code that has explicitly adopted Sendable"; "Complete: Enforce Sendable constraints and actor-isolation checking throughout the entire project or module." (SRC: src-38 §Enabling Strict Concurrency Checking). Under Minimal, Sendable-related problems are presented as warnings (not errors) in Swift 5 to make them easier to address one by one (SRC: src-21 §25:09). Targeted enables Sendable checking for code that has already adopted Swift Concurrency features (async/await, tasks, actors) — e.g. catching captures of non-Sendable values into a newly created task (SRC: src-21 §25:22). Complete checking approximates the intended Swift 6 semantics to completely eliminate data races, applying checks to all code in the module (SRC: src-21 §26:47). To enable complete concurrency checking when running `swift` or `swiftc` directly at the command line, pass `-strict-concurrency=complete` (SRC: src-9 §Checking with command-line invocations). To enable complete concurrency checking in an Xcode project, set the "Strict Concurrency Checking" setting to "Complete"; alternatively, `SWIFT_STRICT_CONCURRENCY` can be set to `complete` in an xcconfig file (SRC: src-9 §Checking with Xcode) (SRC: src-9 §Setting XCConfig).

### @preconcurrency

> "@preconcurrency
> - Type: attribute
> - Usage: Multiple, all around how code built for Swift 6 interacts with code that has not
> - Introduced: SE-0337 Incremental migration to concurrency checking, SE-0423: Dynamic actor isolation enforcement from non-strict-concurrency contexts"
> (SRC: src-47 §`@preconcurrency`)

> "The @preconcurrency attribute is part of the tools that help you incrementally migrate to strict concurrency checking."
> (SRC: src-42 §What is the @preconcurrency attribute?)

> "Like @unchecked Sendable, the @preconcurrency attribute helps you silence concurrency-related warnings without implementing Sendable conformance."
> (SRC: src-42 §What is the @preconcurrency attribute?)

`@preconcurrency` on a nominal declaration indicates the declaration existed before the module fully adopted concurrency, so the compiler should avoid source/ABI breaks (SRC: src-58 §@preconcurrency attribute on nominal declarations). At use sites whose enclosing scope uses Minimal concurrency checking, the compiler suppresses any diagnostics about mismatches in concurrency traits (SRC: src-58 §@preconcurrency attribute on nominal declarations). `@preconcurrency` on `import` reduces the strength of some concurrency-checking violations caused by types imported from that module; useful for importing modules not yet updated with concurrency annotations (SRC: src-58 §@preconcurrency attribute on import declarations). With `@preconcurrency import`, the type remains non-`Sendable`, but the Swift 6 error is downgraded to a warning, and the Swift 5 language mode produces no diagnostics at all (SRC: src-56 §Preconcurrency Import). The compiler-suggested warning text is: "Add '@preconcurrency' to suppress 'Sendable'-related warnings from module '<some module>'" (SRC: src-42 §What is the @preconcurrency attribute?). The compiler warns when `@preconcurrency` is unnecessary, e.g. "'@preconcurrency' attribute on module 'Alamofire' is unused" (SRC: src-42 §Should I import all 3rd party libraries using @preconcurrency?). `@preconcurrency` on a protocol conformance is shorthand that assumes the call is on the actor the conforming type is isolated to and traps if it isn't (SRC: src-24 §25:13). "Annotating a protocol conformance with `@preconcurrency` makes it possible to suppress errors about any isolation mismatches" and inserts runtime checks to ensure the static isolation is enforced (SRC: src-56 §Preconcurrency Conformance).

### Swift 6 language mode

> "Swift 6 now includes a new, opt-in language mode that extends Swift's safety guarantees to prevent data races in concurrent code by diagnosing potential data races in your code as compiler errors."
> (SRC: src-12 §Concurrency)

> "The Swift 6 language mode introduces full enforcement of data isolation."
> (SRC: src-24 §03:19)

> "By default, Swift 6 enables full data race safety checking."
> (SRC: src-9 §Enable data-race safety checking)

> "There is a distinction between the *compiler version* and *language mode*. The Swift 6 compiler supports four distinct language modes: \"6\", \"5\", \"4.2\", and \"4\"."
> (SRC: src-7 §Overview)

> "The Swift 6 language mode is *opt-in*. Existing projects will not switch to this mode without configuration changes."
> (SRC: src-7 §Overview)

The Swift 6 language mode is opt-in: existing projects continue to build with their current language mode, and new projects default to the Swift 5 language mode (SRC: src-3 §Decide when to upgrade to strict checking). When the Swift 6 language mode is enabled, compiler safety checks that were previously optional become required (SRC: src-7 §Overview). Adopting the Swift 6 language mode is entirely under your control on a per-target basis (SRC: src-7 §Overview). Swift 6 was released on June 11, 2024 during WWDC 2024 and became officially available with Xcode 16 (SRC: src-38 §FAQ). Targets that adopt the Swift 6 language mode have complete checking enabled unconditionally and do not require any settings changes (SRC: src-9 §Checking with Swift packages). Swift 6 has improved `Sendable` inference and new compiler analysis for transferring mutable state from one actor to another, which reduces false positives in data-race safety warnings compared to Swift 5.10 (SRC: src-12 §Concurrency).

Swift 6 introduces an opt-in language mode that extends Swift's safety guarantees to prevent data races in concurrent code, diagnosing potential data races as compiler errors (SRC: src-12 §Concurrency). Swift 6 ships with a new Synchronization library for low-level concurrency APIs, including atomic operations and a new mutex API (SRC: src-12 §Concurrency) (SRC: src-38 §Enhanced concurrency support). Typed throws lets functions specify the type of error they throw as part of the function signature (SRC: src-12 §Typed throws) (SRC: src-38 §Typed throws). Swift 6 includes SE-0414 (region-based isolation), SE-0430 (the `sending` keyword), SE-0423 (Objective-C interop), SE-0420 (`async` functions isolated to the same actor as their caller), SE-0401 (removes actor inference for property wrappers), SE-0412 (global variables required to be safe), and SE-0411 (default values inherit function isolation) (SRC: src-44 §Complete concurrency enabled by default).

### Swift 6.2 approachable concurrency

> "This document is an official feature vision document. The Language Steering Group has endorsed the goals and basic approach laid out in this document. This endorsement is not a pre-approval of any of the concrete proposals that may come out of this document."
> (SRC: src-13 §Introduction)

> "Swift 6.2 lowers the barrier to concurrent programming with a set of changes designed to reduce boilerplate and let you write safe concurrent code more naturally"
> (SRC: src-11 §Approachable Concurrency)

> "Swift 6.2 changes this philosophy to stay single threaded by default until you choose to introduce concurrency."
> (SRC: src-28 §31:37)

> "Approachable Concurrency is an actual thing. It's a build setting in Xcode, not just a statement. It's the result of a vision document, and many Swift 6.2 proposals relate to it."
> (SRC: src-39 §Approachable Concurrency in Swift 6.2: A Clear Guide)

The vision document defines a three-phase progressive disclosure model: "1. **Write sequential, single-threaded code**. By default, programmers writing executable projects will write sequential code; there is no runtime parallelism, and therefore no data-race safety errors are surfaced to the programmer. 2. **Write asynchronous code without data-race safety errors**. When programmers need functionality that can suspend, they can start introducing basic uses of async/await... 3. **Introduce parallelism to improve performance.** When the programmer is ready to embrace concurrency to get better performance, they can explicitly offload work from the main actor to the cooperative thread pool, leverage tasks and structured concurrency, etc, all while relying on the compiler to prevent mistakes that risk a data race." (SRC: src-13 §Introduction). Swift 6.2's headline concurrency theme is "Approachable Concurrency" (SRC: src-11 §Approachable Concurrency).

### Default actor isolation (SE-0466)

> "This proposal introduces a new compiler setting for inferring `@MainActor` isolation by default within the module to mitigate false-positive data-race safety errors in sequential code."
> (SRC: src-15 §Introduction)

> "Default Isolation
> - Type: Concept
> - Usage: Control the implicit default isolation
> - Introduced: SE-0466 Control default actor isolation inference"
> (SRC: src-47 §Default Isolation)

> "Default Actor Isolation is a new Swift compiler setting that alters the default behavior of concurrency isolation. Instead of assuming no isolation, like Swift did before, it now assumes that your code should run on the @MainActor unless you say otherwise."
> (SRC: src-40 §What is Default Actor Isolation?)

SE-0466 is implemented in Swift 6.2; part of the "Improving the approachability of data-race safety" vision (SRC: src-15 §Introduction). A new `-default-isolation` compiler flag specifies the default isolation within the module, and a corresponding `SwiftSetting` method specifies the default isolation per target within a Swift package (SRC: src-15 §Proposed solution). The change makes unannotated code in the module implicitly isolated to `@MainActor` rather than non-isolated; code imported from other modules is unaffected by the current module's choice of default (SRC: src-15 §Proposed solution). The only valid arguments to `-default-isolation` are `MainActor` and `nonisolated` (SRC: src-15 §`-default-isolation` compiler flag). If no `-default-isolation` flag is specified, the default isolation for the module is `nonisolated` (SRC: src-15 §`-default-isolation` compiler flag). When the programmer wants concurrency, they can request it explicitly by marking a function or type as `nonisolated` (usable on any declaration as of SE-0449), or define it in a module that doesn't default to main-actor isolation (SRC: src-15 §Proposed solution).

When the default actor isolation is specified as `MainActor`, declarations are inferred to be `@MainActor`-isolated by default (SRC: src-15 §Default actor isolation inference). Default isolation does NOT apply to: declarations with explicit actor isolation; declarations with inferred actor isolation from a superclass, overridden method, protocol conformance, or member propagation; all declarations inside an `actor` type; declarations that cannot have global actor isolation (typealiases, import statements, enum cases, individual accessors); declarations whose primary definition directly conforms to a protocol that inherits `SendableMetatype`; or types nested within a nonisolated type (SRC: src-15 §Default actor isolation inference). The proposal does NOT change the default isolation inference rules for closures (SRC: src-15 §Default actor isolation inference). New Xcode 26 projects have "Default Actor Isolation" set to `MainActor` by default; existing projects have it set to `nonisolated` (SRC: src-35 §Setting your default actor isolation). New projects in Swift 6.2 are set to `@MainActor` isolation by default, while existing projects continue to use the old non-isolated setting (SRC: src-40 §Default Actor Isolation in Swift 6.2). "Changing the default actor isolation for a given module or source file is a source incompatible change" (SRC: src-15 §Source compatibility).

### nonisolated(nonsending) and @concurrent (SE-0461)

> "This proposal changes the behavior of nonisolated async functions to run on the caller's actor by default, and introduces an explicit way to state that an async function always switches off of an actor to run."
> (SRC: src-14 §Introduction)

> "Async functions annotated with `nonisolated(nonsending)` will always run on the caller's actor"
> (SRC: src-14 §`nonisolated(nonsending)` functions)

> "Async functions can be declared to always switch off of an actor to run using the `@concurrent` attribute"
> (SRC: src-14 §`@concurrent` functions)

> "@concurrent
> - Type: annotation
> - Usage: Causes an async function to run on the global executor
> - Introduced: SE-0461 Run nonisolated async functions on the caller's actor by default"
> (SRC: src-47 §`@concurrent`)

> "nonisolated(nonsending)
> - Type: annotation
> - Usage: Causes an async function to inherit the caller's isolation
> - Introduced: SE-0461 Run nonisolated async functions on the caller's actor by default"
> (SRC: src-47 §`nonisolated(nonsending)`)

> "When a function is `nonisolated(nonsending)` it means that the function won't cross actor boundaries. Or, in a more practical sense, a `nonisolated(nonsending)` function will run on the caller's actor."
> (SRC: src-33 §Understanding nonisolated(nonsending))

SE-0461 is implemented in Swift 6.2; the upcoming feature flag is `NonisolatedNonsendingByDefault`; the previous proposal is SE-0338 (SRC: src-14 §Header). The proposal changes execution semantics of nonisolated async functions to "always run on the caller's actor by default"; nonisolated functions then have consistent execution semantics regardless of sync vs. async (SRC: src-14 §Proposed solution). The change is gated behind the `NonisolatedNonsendingByDefault` upcoming feature flag because it can change behavior of existing code (SRC: src-14 §Proposed solution). New syntax can be used to explicitly specify execution semantics in any language mode: `nonisolated(nonsending)` and `@concurrent` (SRC: src-14 §Proposed solution). `@concurrent` is the current default for nonisolated async functions; `nonisolated(nonsending)` becomes the default when the `NonisolatedNonsendingByDefault` upcoming feature is enabled (SRC: src-14 §Proposed solution).

A call to a `nonisolated(nonsending)` async method on a non-Sendable instance from within an actor "continues running on the `self` actor instance"; the non-Sendable value does not leave the actor (SRC: src-14 §`nonisolated(nonsending)` functions). The behavior is "accomplished by implicitly passing an optional actor parameter to the async function. The function will run on this actor's executor." (SRC: src-14 §`nonisolated(nonsending)` functions). `@concurrent` implies `nonisolated` isolation; it's optional to also write an explicit `nonisolated` modifier together with `@concurrent` (SRC: src-14 §`@concurrent` functions). It is an error to use `@concurrent` with isolation other than `nonisolated`, including global actors, isolated parameters, and `@isolated(any)` (SRC: src-14 §`@concurrent` functions). When an `@concurrent` function is called from a context that can run on an actor, sendable checking is performed on argument and result values (SRC: src-14 §`@concurrent` functions). "`@concurrent` cannot be applied to synchronous functions. This is an artificial limitation that could later be lifted if use cases arise." (SRC: src-14 §`@concurrent` functions).

`@concurrent` makes a function always leave the caller's actor and create its own isolation context — behaving like Swift 6.1 `nonisolated async` (SRC: src-33 §Running code away from any actors with @concurrent). "With `@concurrent` we can ensure that a `nonisolated` function runs on the global executor" (SRC: src-34 §Offloading work with @concurrent in Swift 6.2). "Using `@concurrent` is an explicit declaration to offload work to a background thread. Note that doing so introduces a new isolation domain and will require any state involved to be `Sendable`" (SRC: src-34 §Knowing when to use @concurrent). `@concurrent` can be applied to any function that doesn't have its isolation explicitly set, including a function defined on a `@MainActor` class or a function defined on an `actor` (SRC: src-34 §Offloading work with @concurrent in Swift 6.2). `@concurrent` cannot be applied to functions whose isolation is defined explicitly (SRC: src-34 §Offloading work with @concurrent in Swift 6.2).

### Approachable Concurrency build setting

> "Xcode 26 allows developers to opt-in to several of Swift 6.2's features that will make concurrency more approachable to developers through a compiler setting called 'Approachable Concurrency' or `SWIFT_APPROACHABLE_CONCURRENCY`."
> (SRC: src-32 §Intro)

> "In the Swift 6 language mode, there are only two flags 'Approachable Concurrency' changes: `InferIsolatedConformances` and `NonisolatedNonsendingByDefault`."
> (SRC: src-50 §"Approachable Concurrency")

The build setting key is `SWIFT_APPROACHABLE_CONCURRENCY` and is found by searching "approachable concurrency" or "approachable" in build settings (SRC: src-32 §How to enable approachable concurrency in Xcode?). Setting `SWIFT_APPROACHABLE_CONCURRENCY` to `Yes` for a target opts the target in to all five upcoming features at once (SRC: src-32 §How to enable approachable concurrency in Xcode?). The five features grouped under Approachable Concurrency are: `nonisolated(nonsending)` By Default, Infer Sendable for Methods and Key Path Literals, Infer Isolated Conformances, Global-actor-isolated Types Usability, and Disable Outward Actor Isolation Inference (SRC: src-32 §Which settings are part of approachable concurrency?). For Swift 5 language mode packages, the equivalent of Approachable Concurrency requires enabling all five upcoming features: `NonisolatedNonsendingByDefault`, `InferIsolatedConformances`, `InferSendableFromCaptures`, `DisableOutwardActorInference`, `GlobalActorIsolatedTypesUsability` (SRC: src-32 §Enabling approachable concurrency in a Swift Package). All approachable-concurrency language changes can be found and enabled under the *Swift Compiler - Concurrency* section of Xcode build settings (SRC: src-28 §36:48). Approachable Concurrency is enabled by default for new projects, but you must opt in for existing ones (SRC: src-39 §Enabled by default for new projects, opt-in for existing). "Approachable Concurrency is an Xcode-specific build setting that controls a group of compiler flags; from the Swift compiler's perspective there is no such thing as 'Approachable Concurrency'" (SRC: src-50 §"Approachable Concurrency").

`DisableOutwardActorInference` (SE-0401, since Swift 5.9, always enabled in Swift 6 language mode): removes the rule where a property wrapper with global actor isolation could automatically apply that isolation to the entire type using it (SRC: src-39 §Disable Outward Actor Isolation Inference). `GlobalActorIsolatedTypesUsability` (SE-0434, since Swift 6.0, always enabled in Swift 6 language mode): makes global-actor-isolated types easier to use; lets you access `Sendable` properties more easily, automatically treats certain functions and closures as `@Sendable`, and safely allows capturing non-Sendable values in isolated closures (SRC: src-39 §Usability of global-actor-isolated types). `InferIsolatedConformances` (SE-0470, since Swift 6.2): allows types isolated to a global actor to conform to protocols in a way limited to their actor's context (SRC: src-39 §Global-actor isolated conformances). `InferSendableFromCaptures` (SE-0418, since Swift 6.0, always enabled in Swift 6 language mode): automatically infers `@Sendable` for methods and key path literals when safe (SRC: src-39 §Inferring `Sendable` for methods and key path literals). `NonisolatedNonsendingByDefault` (SE-0461, since Swift 6.2): runs nonisolated async functions on the caller's actor by default unless the function is explicitly marked `@concurrent` (SRC: src-39 §nonisolated(nonsending) by Default).

## Patterns and best practices

- **Quote canonical Sendable definition before reasoning about thread safety.** A `Sendable` type is one whose values can be shared across arbitrary concurrent contexts without introducing a risk of data races (SRC: src-4 §Sendable).

- **Prefer structured concurrency over unstructured tasks.** "Whenever possible, prefer structured Tasks. The benefits of structured concurrency discussed later do not always apply to unstructured tasks." (SRC: src-23 §01:48). Structured concurrency is simpler, supports automatic cancellation, and encourages static isolation requirements (SRC: src-46 §Unstructured When Structured Would Work).

- **Move expensive work off the main actor.** Code on the Main Actor must finish quickly; long work should be moved off into a normal Actor or a detached task, with only small UI-update units remaining on the Main Actor (SRC: src-22 §03:55). Excessive state on the main actor creates contention: many tasks hopping to the main thread can add up to UI glitches even if individual operations are quick (SRC: src-25 §24:15).

- **Use `@MainActor` to enforce main-thread invariants.** Annotate a function with `@MainActor` so the compiler won't let it be called from anywhere other than on the main thread; the assertion can be removed (SRC: src-20 §28:23). Limitations of asserts: you might forget them; you can't assert on access to stored properties without lots of boilerplate; better to let the compiler enforce these rules (SRC: src-20 §27:58).

- **Encapsulate state mutation in synchronous actor methods.** Design well for reentrancy: perform mutation of actor state within synchronous code, ideally within a synchronous function so all state changes are well-encapsulated; restore consistency before an `await` (SRC: src-18 §12:16). Synchronous code in an actor provides a critical section, whereas an `await` interrupts a critical section (SRC: src-60 §"Interleaving" execution with reentrant actors).

- **Prefer non-Sendable first design for models.** Model classes used with the UI should likely start on the main actor; if they later need background work, make them `nonisolated` but probably not Sendable (SRC: src-25 §21:27). Keeping model classes non-Sendable prevents concurrent modification; making a class Sendable usually requires low-level synchronization like a lock (SRC: src-25 §21:53). Reference types are usually not appropriate to mark `Sendable`; value types possibly or probably are (SRC: src-45 §Everything should be Sendable).

- **Decision order for resolving a data race.** "(1) ask whether the mutable state needs to be shared at all — often you can avoid sharing it; (2) if it must be shared, extract what you need into a value type that is safe to send; (3) only if neither works, isolate the state to an actor such as `MainActor`" (SRC: src-26 §19:17).

- **Bridge completion handlers via continuations.** Wrap a completion-handler-based call inside `withCheckedThrowingContinuation` and call `continuation.resume(...)` with the result inside the completion handler (SRC: src-16 §29:47). "Always use the withCheckedContinuation API for continuations unless performance is absolutely critical. Checked continuations automatically detect misuse and flag an error." (SRC: src-22 §23:27).

- **Use `@preconcurrency` only for genuinely needed warnings.** Importing libraries with `@preconcurrency` by default is discouraged — only use it where there is an actual concurrency warning to suppress (SRC: src-42 §Should I import all 3rd party libraries using @preconcurrency?). Once a library maintainer adds support for concurrency, the developer can remove the `@preconcurrency` attribute (SRC: src-42 §Revisiting pre-concurrency imports regularly).

- **Make the smallest unit of work `@concurrent`.** The recommended pattern is to make the smallest unit of work `@concurrent` (e.g. only the `decode` step) to avoid introducing concurrency where it isn't needed (SRC: src-34 §Knowing when to use @concurrent). When a function is already `await`ing a network call, the suspension already frees the calling actor, so adding `@concurrent` is unnecessary (SRC: src-34 §Knowing when to use @concurrent).

- **Recommended app architecture.** Views/view-controllers on the main actor; other program logic separated using other actors for shared state and tasks for independent work, shuttling between them as needed (SRC: src-21 §18:26). For an entire back-end class, instead of putting everything on the main actor, change the class itself to be an actor — leaves the main thread free for UI work (SRC: src-20 §32:32).

- **Capture values in closure capture lists for Sendable closures.** Pattern to fix the "@MainActor property in a sendable closure" error: copy the needed value into the closure's capture list (e.g. capture a `Bool` like `pulse`) so you send a sendable copy instead of `self` (SRC: src-27 §15:52). Often it's better to avoid the problem by not having mutable variables in the first place — change `var` to `let` by setting the value once (SRC: src-20 §26:21).

- **Bound concurrency in dynamic task groups.** Pattern: create up to max concurrent tasks; once max is running, wait for one to finish; if the stop condition isn't met, create a new task to keep making progress (SRC: src-23 §11:28).

- **Profile before adopting concurrency.** "The optimizations you make with Swift concurrency should always be based on data from analysis tools, such as the time profiler instrument. If you can make your code more efficient without introducing concurrency, you should always do that first." (SRC: src-26 §21:50). Only adopt Swift concurrency where the cost of introducing concurrency outweighs the cost of managing it (SRC: src-19 §22:20).

- **Prefer awaiting main-actor work over MainActor.run.** `MainActor.run` is rarely the right solution; prefer letting Swift concurrency's static tools (e.g. `await doMainActorStuff()` directly) prevent misuse and keep code simpler (SRC: src-46 §`MainActor.run`).

- **Prefer a `@concurrent` async function over `Task.detached`.** Recommended alternative to `Task.detached`: define the work as a `@concurrent` async function and call it with a plain `Task { await ... }` from the isolated context (SRC: src-46 §`Task.detached`).

- **Configure Swift 6.2 settings for app modules.** Recommended build settings: enable Approachable Concurrency for all projects; for UI-interacting modules also set default actor isolation to 'main actor' (SRC: src-25 §26:48).

## Common pitfalls

- **Data races have non-local effects.** "Data races occur when two separate threads concurrently access the same data and at least one of those accesses is a write." (SRC: src-18 §00:29). Data races are notoriously hard to avoid and debug (SRC: src-18 §01:18). "Because data races depend on the ordering of concurrent operations, they can be very difficult to reproduce and debug." (SRC: src-3 §Overview). "Data races can cause your app to crash, misbehave, or corrupt user data." (SRC: src-3 §Overview).

- **State can change across `await` even on a single actor.** "It is important to ensure that you haven't made assumptions about that state prior to the await that may not hold after the await." (SRC: src-18 §10:09). Multiple `await`s against the same actor's state should not assume that state is unchanged between them — between awaits, the actor can do other (e.g., higher-priority) work (SRC: src-21 §21:17).

- **Continuations must be resumed exactly once.** "Continuation callbacks have a special requirement: they must be called exactly once, no more, no less." (SRC: src-22 §22:14). "If the callback is called twice, the program will crash or misbehave. If the callback is never called, the task will leak." (SRC: src-22 §22:32). "If a continuation is resumed multiple times in the same function, however, this is a more serious error as it can corrupt program data." (SRC: src-16 §31:18). "Resume must be called exactly once on every path." (SRC: src-16 §30:56).

- **Establishing an async context with `Task` is easy — but ordering is tricky.** Establishing an async context with `Task { ... }` is easy mechanically but ordering of work is tricky; the mental model is that any `Task` body could begin with `try await Task.sleep(for: .seconds(0...10))`, i.e., arbitrary delay (SRC: src-45 §Establishing an async context is easy).

- **Avoid blocking primitives inside tasks.** "It's possible for code within a task to perform a blocking call, such as blocking file or network IO, or acquiring locks, without suspending. This breaks the requirement for tasks to make forward progress." (SRC: src-22 §20:06). "Primitives like semaphores and condition variables are unsafe to use with Swift concurrency." (SRC: src-19 §25:58). "Don't use `DispatchSemaphore` or `DispatchGroup` to wait on async work. It could be very rare, but you are eventually going to deadlock." (SRC: src-46 §Blocking for Async Work). You should be careful not to hold locks across an await (SRC: src-19 §23:39).

- **Deinit is non-isolated by default.** "Even if a type has actor isolation, deinitializers are _always_ non-isolated." (SRC: src-56 §Non-Isolated Deinitialization). Calling actor-isolated methods from a deinit produces: "call to actor-isolated instance method 'stopNotifications()' in a synchronous nonisolated context" (SRC: src-56 §Non-Isolated Deinitialization). Fix: use an unstructured `Task` to first capture and then operate on the isolated values; "it is _critical_ to ensure you do not capture `self`, even implicitly." (SRC: src-56 §Non-Isolated Deinitialization). "**Never** extend the life-time of `self` from within `deinit`. Doing so will crash at runtime." (SRC: src-56 §Non-Isolated Deinitialization). SE-0371 introduces the ability to mark the deinitializers of actor-isolated classes as `isolated`, allowing them to safely access data elsewhere in the class (SRC: src-43 §Isolated synchronous deinit).

- **Global mutable state under strict concurrency.** "Global state, including static variables, are accessible from anywhere in a program. This visibility makes them particularly susceptible to concurrent access." (SRC: src-56 §Unsafe Global and Static Variables). A non-isolated, mutable global variable produces: "global variable 'supportedStyleCount' is not concurrency-safe because it is non-isolated global shared mutable state" (SRC: src-56 §Sendable Types). Three remediation notes accompany the error: convert to `let`, restrict to the main actor, or unsafely mark as concurrency-safe if accesses are protected by external synchronization (SRC: src-56 §Sendable Types). For a global `var` Sendable value, the compiler suggests options: (1) make it a `let` (immutable), (2) tie it to a global actor (e.g., `@MainActor`), (3) use `nonisolated(unsafe)` as a last resort (SRC: src-24 §13:37). Marking a global with `nonisolated(unsafe)` is "Not recommended unless you're certain it's safe" (SRC: src-44 §Complete concurrency enabled by default).

- **Closure captures can introduce data races.** Closures in Swift capture variables by reference, so capturing a mutable variable creates the possibility for shared mutable state and race conditions (SRC: src-20 §25:35). One fix: add the variable to the closure's capture list so it's captured as a copy (SRC: src-20 §26:01).

- **Protocol conformance under isolation.** A protocol with no explicit isolation implies non-isolated; non-isolated protocol requirements can be called from generic code in any isolation domain (SRC: src-56 §Under-Specified Protocol). If a synchronous, non-isolated requirement is implemented by a conforming type that accesses actor-isolated state, Swift 6 produces the error: "main actor-isolated instance method 'applyStyle()' cannot be used to satisfy nonisolated protocol requirement", with the note "add 'nonisolated' to 'applyStyle()' to make this instance method not isolated to the actor" (SRC: src-56 §Under-Specified Protocol). The protocol conformance isolation mismatch problem is common enough to have its own section in the "Common Compiler Errors" page of the Swift 6 migration guide (SRC: src-50 §Nonisolated protocols).

- **Reference types break actor mutual exclusion.** "Reference types allow shared mutable state to be passed around and when you do that, you can break the mutual exclusion the actors provide by allowing them to both access shared state simultaneously." (SRC: src-24 §02:49).

- **Synchronizing state in cancellation handlers.** "Note that because the cancellation handler runs immediately, the state machine is shared mutable state between the cancellation handler and main body, which can run concurrently." (SRC: src-23 §07:16). Actors are not the right tool for shared state in a cancellation handler because you can't guarantee the order operations run on an actor (SRC: src-23 §07:38).

- **Apparent need for `Sendable` types is often a symptom.** "Sometimes the _apparent_ need for a `Sendable` type can actually be the symptom of a more fundamental isolation problem. The only reason a type needs to be `Sendable` is to cross isolation boundaries. If you can avoid crossing boundaries altogether, the result can often be both simpler and a better reflection of the true nature of your system." (SRC: src-56 §Latent Isolation). "Lack of `MainActor` isolation like this is, by far, the most common form of latent isolation." (SRC: src-56 §Latent Isolation). "Needing lots of stuff to be `Sendable` is a usually sign you have too many isolation boundaries. A big cause of this is introducing too many actors into your code." (SRC: src-45 §Everything should be Sendable).

- **Split isolation.** "This is a term I've come up with for a type that uses more than one isolation domain internally." (SRC: src-46 §"Split Isolation"). A split-isolation type is not `Sendable`; if created off the `MainActor` it can never be moved back to the `MainActor`, leaving the `MainActor` property inaccessible (SRC: src-46 §"Split Isolation").

- **Stateless actors.** The purpose of an actor is to protect mutable state — actors without instance properties have no state to protect (SRC: src-46 §Stateless Actors). For "stateless actors" whose only purpose is to push work off the main thread, prefer a non-isolated `async` function instead of an actor (SRC: src-46 §Stateless Actors).

- **Cascading errors during migration.** After turning on strict concurrency checking, you might see a large number of new compiler errors and warnings (SRC: src-3 §Upgrade a project to Swift 6). Don't panic when complete concurrency checking generates hundreds of warnings — many share root causes (SRC: src-24 §28:02). Cascading compiler errors can overwhelm — keep changes isolated and add shims so old code keeps working during migration (SRC: src-20 §34:30). Resist the temptation to mash the fix-it button when you're not sure how or why it'll fix the issue (SRC: src-20 §34:22). Resist blending refactoring with enabling data race safety — too much change at once forces backtracking (SRC: src-24 §08:26).

- **Unmarked Sendable closures across isolation boundaries.** A callback closure that crosses isolation boundaries but is missing `@Sendable` violates a critical concurrency invariant; an un-migrated module that fails to mark a closure `@Sendable` results in incorrect actor inference; the code compiles but crashes at runtime (SRC: src-10 §Unmarked Sendable Closures). "It is not possible for the compiler to detect or diagnose the *lack* of compiler-visible information." (SRC: src-10 §Unmarked Sendable Closures).

- **Disabling warnings is dangerous.** Disabling concurrency warnings in Swift 5 mode produces "an extremely unsafe dialect of the language" with basically no rules; the compiler-based concurrency system cannot work when checks are disabled (SRC: src-45 §I'm running into problems, but warnings are disabled).

- **Apple framework annotation gaps.** Not all of Apple's code is Swift 6 compatible/friendly; expect to write workarounds for things like `CLLocationManagerDelegate` and other Apple framework objects (SRC: src-36 §Pitfalls, caveats, and dangers). For older delegate-based APIs (CoreLocation predates Swift concurrency), you can put the delegate type entirely on `@MainActor`, then mark the callback `nonisolated` and wrap main-actor work in `MainActor.assumeIsolated` (SRC: src-24 §39:18).

## Migration playbook

The official migration overview describes incremental migration: enable strict concurrency for Swift 5 projects, demonstrate Swift 6 mode enablement, present strategies to resolve common problems, and provide techniques for incremental adoption (SRC: src-7 §Overview). The migration strategy has three key steps: select a module, enable stricter checking with Swift 5, and address warnings (SRC: src-8 §Strategy). The migration process is inherently iterative — even a single change in one module can have a large impact on the state of the project as a whole (SRC: src-8 §Strategy). The guiding principle when investigating warnings is to "express what is true now — resist the urge to refactor your code to address issues" (SRC: src-8 §Address Warnings).

### Stage 1 — Strict concurrency checking under Swift 5

You can start using new features from Swift 6, like strict concurrency checking, before upgrading your project to the Swift 6 language mode (SRC: src-3 §Upgrade a project to Swift 6). To enable new language features, open build settings, choose Swift Compiler - Upcoming Features, then select Yes next to the features you want to adopt (SRC: src-3 §Upgrade a project to Swift 6). As you prepare to upgrade to the Swift 6 language version, you can increase the level of concurrency checking by changing the Strict Concurrency Checking build setting from Minimal to Complete (SRC: src-3 §Upgrade a project to Swift 6). For Swift 5.9 or Swift 5.10 tools, enable complete concurrency checking for a target via `SwiftSetting.enableExperimentalFeature("StrictConcurrency")` in the Swift settings for the given target (SRC: src-9 §Checking with Swift packages). For Swift 6.0 tools or later, use `SwiftSetting.enableUpcomingFeature("StrictConcurrency")` in the Swift settings for a pre-Swift 6 language mode target (SRC: src-9 §Checking with Swift packages). Start by enabling a single upcoming concurrency feature so you can focus on one specific type of problem at a time (SRC: src-8 §Use the Swift 5 Language Mode). Upcoming concurrency feature flags can be enabled independently and in any order (SRC: src-8 §Use the Swift 5 Language Mode). After addressing issues uncovered by upcoming feature flags, the next step is to enable data race safety for the module, which turns on all of the compiler's remaining data isolation checks (SRC: src-8 §Use the Swift 5 Language Mode).

### Stage 2 — Switch to Swift 6 language mode

To upgrade your project to the Swift 6 language mode, open build settings and choose Swift Compiler - Language > Swift Language Version (SRC: src-3 §Upgrade a project to Swift 6). A `Package.swift` file that uses `swift-tools-version` of `6.0` enables the Swift 6 language mode for all targets (SRC: src-9 §Swift 6 mode with Swift packages). The language mode for the package as a whole can be set using the `swiftLanguageModes` property of `Package` (SRC: src-9 §Swift 6 mode with Swift packages). The language mode can be changed on a per-target basis using the `swiftLanguageMode` build setting (SRC: src-9 §Swift 6 mode with Swift packages). The `-swift-version 6` flag can be passed in a Swift package manager command-line invocation using the `-Xswiftc` flag (SRC: src-9 §Swift 6 mode with command-line invocations). To enable Swift 6 language mode when running `swift` or `swiftc` directly at the command line, pass `-swift-version 6` (SRC: src-9 §Swift 6 mode with command-line invocations). In Xcode, the language mode is controlled by setting the "Swift Language Version" build setting to "6" (SRC: src-9 §Swift 6 mode with Xcode). The `SWIFT_VERSION` build setting can be set to `6` in an xcconfig file (SRC: src-9 §Setting XCConfig).

For Swift packages, set `swift-tools-version` to 6.0 in `Package.swift` to enable Swift 6 language mode for all targets (SRC: src-38 §Change the Swift Language Version to Swift 6). Individual targets can stay on an older Swift version using `.swiftLanguageMode(.v5)` in `swiftSettings` (SRC: src-38 §Change the Swift Language Version to Swift 6). After updating the language version, prior `swiftSettings` for upcoming features or strict concurrency can be removed because they are enabled by default (SRC: src-38 §Change the Swift Language Version to Swift 6). Migration steps for both Xcode projects and Swift Packages: (1) determine isolated part, (2) enable upcoming Swift 6 features one by one, (3) increase strict concurrency checking from minimal to targeted to complete, (4) change language mode to Swift 6 (SRC: src-38 §Incrementally migrating your Xcode Projects and packages to Swift 6).

### Migration ordering

If your app is organized into multiple modules, you can migrate your code one module at a time (SRC: src-3 §Decide when to upgrade to strict checking). It's usually easier to migrate the app first, and then migrate the modules it depends on (SRC: src-3 §Decide when to upgrade to strict checking). It can be easier to start with the outer-most root module in a project, which by definition is not a dependency of any other module — changes there can only have local effects (SRC: src-8 §Begin from the Outside). Recommended migration approach: do not perform Sendable / MainActor audits up front — let the compiler diagnostics guide you to places that need fixing, like a pair programmer (SRC: src-24 §07:01). Migration step-by-step process per target: (1) enable complete concurrency checking, (2) resolve all warnings, (3) enable Swift 6 mode (locks in changes, prevents regressions), (4) move to next target, (5) optionally do whole-app refactoring after enabling everywhere (SRC: src-24 §07:35). Start enabling complete checking on the UI layer (top-down): UI uses APIs like SwiftUI/UIKit guaranteed to run on the main thread (SRC: src-24 §11:28). Networking layers can be a good starting point for strict concurrency adoption since they enable async/await further up the stack (SRC: src-38 §Enabling Strict Concurrency Checking).

You don't have to fix all reported data races at once; you can fix some, switch back to Swift 5 language mode or minimal concurrency checking, and continue fixing the remaining data races later (SRC: src-3 §Upgrade a project to Swift 6). You don't have to eliminate all warnings to move on — sometimes very minor changes can have a significant impact, and you can always return to a module once one of its dependencies has been updated (SRC: src-8 §Iteration).

### Stage 3 — Enable Swift 6.2 approachability features

Some of the Swift 6.2 language changes are opt-in because they require changes in your project to adopt (SRC: src-28 §36:42). All approachable-concurrency language changes can be found and enabled under the *Swift Compiler - Concurrency* section of Xcode build settings; they can also be enabled in a Swift package manifest using the `SwiftSettings` API (SRC: src-28 §36:48) (SRC: src-28 §36:56). Migration tooling helps identify code patterns that will no longer compile or change behavior when an upcoming feature is enabled, surfacing them as warnings; migration tooling provides fix-its to update code automatically to preserve its existing behavior under upcoming features (SRC: src-11 §Migration to upcoming features). Swift 6.2 includes migration tooling to help make the necessary code changes automatically (SRC: src-28 §37:03).

For SwiftPM packages, the mechanism for default isolation uses a new `SwiftSetting` called `defaultIsolation`; passing `MainActor.self` makes the compiler assume a `@MainActor` default; passing `nil` (or omitting it) preserves the current `nonisolated` default (SRC: src-48 §Controlling the default) (SRC: src-15 §`SwiftSetting.defaultIsolation` method). The package's Swift tools version must be set to 6.2 to make the `defaultIsolation` setting available (SRC: src-40 §Changing the Default Actor Isolation for Swift packages). Newly created Swift Packages default to the Swift 6.2 toolchain and Swift 6 language mode, which means most approachable concurrency features are on by default; only `NonisolatedNonsendingByDefault` and `InferIsolatedConformances` need to be enabled manually via `swiftSettings` (SRC: src-32 §Enabling approachable concurrency in a Swift Package). For SPM Packages, a newly created package does not have its `defaultIsolation` flag set, so a new SPM Package will not isolate code to the MainActor by default (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages). A newly created SPM Package also won't have Approachable Concurrency turned on, and won't have `NonIsolatedNonSendingByDefault` turned on by default (SRC: src-37 §Understanding how Main Actor isolation is applied for new SPM Packages).

### Migration: bridging unmigrated code

Dynamic isolation can be essential for interfacing a Swift 6 component with another that has not yet been updated, even within the same module (SRC: src-10 §Dynamic Isolation). The `MainActor` type has a `run` method to manually switch isolation in an asynchronous context (SRC: src-10 §Explicit MainActor Context). "The `assumeIsolated` method is synchronous and exists to recover isolation information from runtime back into the type-system by preventing execution if the assumption was incorrect." (SRC: src-10 §Explicit MainActor Context). `assumeIsolated` tells Swift that code is already running on a particular actor; it does not start a new task (SRC: src-24 §24:15). `assumeIsolated` traps and stops the program if the function is ever called from somewhere other than the asserted actor — better than a race that could corrupt user data (SRC: src-24 §24:43). Internal-Only Isolation: keep static `@MainActor` annotations on stored properties internally and use `MainActor.assumeIsolated` inside methods to localize changes within a type (SRC: src-10 §Internal-Only Isolation). Internal-only isolation should be used only as a temporary solution and only when other options are exhausted (SRC: src-10 §Internal-Only Isolation). Modules can be migrated in a way that improves their APIs for Swift 6 without breaking existing clients via `@preconcurrency` (SRC: src-10 §Backwards Compatibility).

For protocol-conformance isolation mismatch, four solutions are available. Solution 1 (dynamic isolation): mark `==` as `nonisolated` to match the protocol, then wrap the body in `MainActor.assumeIsolated { ... }` (SRC: src-50 §Dynamic isolation). Solution 2 (preconcurrency conformance, Swift 6.0+): write `extension ImageModel: @preconcurrency Equatable { ... }` (SRC: src-50 §Preconcurrency conformance). Solution 3 (isolated conformance, Swift 6.2+): write `extension ImageModel: @MainActor Equatable { ... }` to constrain the conformance to a particular global actor (SRC: src-50 §Isolated Conformances). Solution 4 (implicit isolated conformance): with `InferIsolatedConformances` enabled, just write `extension ImageModel: Equatable { ... }` on a `@MainActor` type (SRC: src-50 §Implicit too). Solution 5 (no isolation at all): mark the type itself `nonisolated` (SRC: src-50 §No isolation at all!).

## Tooling

### Package.swift configuration

A `Package.swift` file that uses `swift-tools-version` of `6.0` enables the Swift 6 language mode for all targets (SRC: src-9 §Swift 6 mode with Swift packages). The language mode for the package as a whole can be set using the `swiftLanguageModes` property of `Package` (SRC: src-9 §Swift 6 mode with Swift packages). The language mode can be changed on a per-target basis using the `swiftLanguageMode` build setting (SRC: src-9 §Swift 6 mode with Swift packages). To use Swift 6 language mode when available while continuing to support older modes with a single `Package.swift`, specify `swiftLanguageVersions: [.version("6"), .v5]` to support pre-6.0 swift-tools-version (SRC: src-9 §Swift 6 mode with Swift packages). If a package needs to continue supporting earlier Swift toolchain versions and you want to use per-target `swiftLanguageMode`, you must create a version-specific manifest for pre-6 toolchains (e.g., `Package@swift-5.9.swift`) (SRC: src-9 §Swift 6 mode with Swift packages).

A `SwiftSetting.defaultIsolation` method on `SwiftSetting` is provided to specify default actor isolation per target in a Swift package manifest (SRC: src-15 §`SwiftSetting.defaultIsolation` method). The only valid values for the `globalActor` argument are `MainActor.self` and `nil`; `nil` corresponds to `nonisolated` (SRC: src-15 §`SwiftSetting.defaultIsolation` method). When no `.defaultIsolation` setting is specified, the default isolation within the module is `nonisolated` (SRC: src-15 §`SwiftSetting.defaultIsolation` method).

### Compiler flags

The `-default-isolation` flag controls the default actor isolation for all code in the module; only valid arguments are `MainActor` and `nonisolated` (SRC: src-15 §`-default-isolation` compiler flag). Compiler flag `-default-isolation MainActor` sets the default isolation for a module/target to the main actor (SRC: src-11 §Single-threaded by default). The `-disable-dynamic-actor-isolation` compiler flag suppresses all runtime enforcement of dynamic actor isolation for a module (SRC: src-10 §Unmarked Sendable Closures). "This flag should be used with caution. Disabling these runtime checks will permit data isolation violations." (SRC: src-10 §Unmarked Sendable Closures). The `-strict-concurrency=complete` compiler flag enables complete concurrency checking as warnings (SRC: src-9 §Enable data-race safety checking as warnings).

### Xcode build settings

In Xcode, the language mode is controlled by setting the "Swift Language Version" build setting to "6" (SRC: src-9 §Swift 6 mode with Xcode). The build setting that controls default isolation is named "Default Actor Isolation"; it is found in Xcode's build settings (SRC: src-35 §Setting your default actor isolation). The build setting key for approachable concurrency is `SWIFT_APPROACHABLE_CONCURRENCY` (SRC: src-32 §How to enable approachable concurrency in Xcode?). Approachable Concurrency defaults to `No` as of Xcode 26 Beta 2 (SRC: src-32 §How to enable approachable concurrency in Xcode?). New Xcode 26 projects enable two new features by default: global actor isolation set to `MainActor.self`, and Approachable Concurrency (SRC: src-37 §Understanding how Main Actor isolation is applied by default in Xcode 26). In an xcconfig file, `SWIFT_VERSION = 6;` enables Swift 6 mode and `SWIFT_STRICT_CONCURRENCY = complete;` enables complete strict concurrency (SRC: src-9 §Setting XCConfig).

### Debugging and profiling

LLDB now follows execution into asynchronous functions as you step through code running in a Swift task, even if that requires switching between threads (SRC: src-28 §07:48). The debugger understands Swift's task-centric model and can show which task is executing (SRC: src-28 §07:58). New debugger commands like `swift task info` provide info about the currently executing task such as its priority and child tasks (SRC: src-28 §08:15). "Named tasks: Assign human-readable names when creating tasks, which are surfaced in the task context in debugging and profiling tools." (SRC: src-11 §Enhanced async debugging). `Task.init()` and `Task.detached()` accept an optional `name` parameter; `addTask()` and `addTaskUnlessCancelled()` for task groups also accept a name (SRC: src-43 §Task Naming). Instruments 14 introduces a Swift Concurrency template that captures and visualizes concurrency activity in your app to locate problems and improve performance (SRC: src-22 §02:12). Top-level Swift Tasks instrument statistics: Running Tasks (executing simultaneously), Alive Tasks (present at a given time), and Total Tasks (cumulative tasks created) (SRC: src-22 §05:15).

## Interop

### Bridging completion handlers via continuations

Callback-based functions can be wrapped into asynchronous versions using continuations (SRC: src-10 §Wrapping Callback-Based Functions). The pattern wraps a completion-handler call inside `withCheckedThrowingContinuation` and resumes the continuation with the result inside the completion handler (SRC: src-16 §29:47) (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods). For Combine pipelines that emit a single output, a `singleOutput()` async extension on `Publisher` can be implemented using `withCheckedThrowingContinuation` and `sink` (SRC: src-51 §Adapting single-output Combine publishers).

> "You have to take care to *resume* the continuation *exactly once*. If you miss invoking it, the calling task will remain suspended indefinitely. On the other hand, resuming a checked continuation more than once will cause an expected crash, protecting you from undefined behavior."
> (SRC: src-10 §Wrapping Callback-Based Functions)

### Objective-C interop

In SDKs that support Swift concurrency, frameworks add `async`-`await` versions of most functions that previously took completion handlers; updating call sites to those versions removes completion handlers (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods). As of Swift 5.5, the Swift compiler automatically generates async alternatives for completion-handler APIs imported from Objective-C (SRC: src-16 §24:57). The compiler also generates async alternatives for delegate methods that pass a completion handler to you (SRC: src-16 §25:10). Clang's `__attribute__((swift_attr(...)))` mechanism lets C/Objective-C APIs expose Swift concurrency support (SRC: src-10 §C/Objective-C). Foundation provides annotation macros in `NSObjCRuntime.h` for projects that import Foundation (SRC: src-10 §C/Objective-C). `NS_SWIFT_UI_ACTOR` is equivalent to annotating a type using `@MainActor` in Swift (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries). Nonisolated functions imported from Objective-C that match the SE-0297 import-as-async heuristic will implicitly be imported as `nonisolated(nonsending)` (SRC: src-14 §Import-as-async heuristic).

A method whose isolation was accidentally inferred as `@MainActor` from an enclosing `NS_SWIFT_UI_ACTOR` type but documents non-main-thread invocation is missing a `nonisolated` annotation (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries). Swift 6 detects such missing isolation issues automatically by injecting executor checks and crashing at runtime when expectations are violated (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries). The runtime crash uses `dispatch_assert_queue` to verify the executor matches the expected isolation (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries). Until the library is fixed, client code can witness the method using a `nonisolated` override (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries). The long-term solution is for the library to add `NS_SWIFT_NONISOLATED` to the affected method (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).

### AsyncStream

The Swift concurrency system includes "more 'Combine-like' ways to emit dynamic streams of values over time (such as async sequences and streams)" beyond single-output adaptation (SRC: src-51 §Adapting single-output Combine publishers).

## Code examples

### Defining and calling an async function

```swift
// From src-6 §Defining and Calling Asynchronous Functions
func listPhotos(inGallery name: String) async -> [String] {
    let result = // ... some asynchronous networking code ...
    return result
}

let photoNames = await listPhotos(inGallery: "Summer Vacation")
let sortedNames = photoNames.sorted()
let name = sortedNames[0]
let photo = await downloadPhoto(named: name)
show(photo)
```

### async and throws together

```swift
// From src-16 §08:30 — async/throws function signature and body
func fetchThumbnail(for id: String) async throws -> UIImage {
    let request = thumbnailURLRequest(for: id)
    let (data, _) = try await URLSession.shared.data(for: request)
    let maybeImage = UIImage(data: data)
    guard let thumbnail = await maybeImage?.thumbnail else {
        throw ThumbnailFailedError()
    }
    return thumbnail
}
```

### Calling async functions in parallel via async let

```swift
// From src-6 §Calling Asynchronous Functions in Parallel
async let firstPhoto = downloadPhoto(named: photoNames[0])
async let secondPhoto = downloadPhoto(named: photoNames[1])
async let thirdPhoto = downloadPhoto(named: photoNames[2])

let photos = await [firstPhoto, secondPhoto, thirdPhoto]
show(photos)
```

### TaskGroup for dynamic concurrency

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

### Cooperative cancellation in a loop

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

### Defining an actor

```swift
// From src-60 §Proposed solution > Actors
actor BankAccount {
  let accountNumber: Int
  var balance: Double

  init(accountNumber: Int, initialDeposit: Double) {
    self.accountNumber = accountNumber
    self.balance = initialDeposit
  }
}
```

### Cross-actor async transfer with internal mutation

```swift
// From src-60 §Proposed solution > Actor isolation (correct async transfer)
extension BankAccount {
  func transfer(amount: Double, to other: BankAccount) async throws {
    assert(amount > 0)

    if amount > balance {
      throw BankError.insufficientFunds
    }

    print("Transferring \(amount) from \(accountNumber) to \(other.accountNumber)")

    balance = balance - amount
    await other.deposit(amount: amount)
  }
}
```

### Sendable closure literal

```swift
// From src-4 §Sendable Functions and Closures
let sendableClosure = { @Sendable (number: Int) -> String in
    if number > 12 {
        return "More than a dozen."
    } else {
        return "Less than a dozen"
    }
}
```

### Sendable struct and conditional Sendable conformance

```swift
// From src-18 §20:22 (Sendable struct)
struct Book: Sendable {
    var title: String
    var authors: [Author]
}
```

```swift
// From src-18 §20:43 (conditional Sendable conformance)
struct Pair<T, U> {
    var first: T
    var second: U
}

extension Pair: Sendable where T: Sendable, U: Sendable { }
```

### Bridging a callback-based API with withCheckedThrowingContinuation

```swift
// From src-16 §29:47 — withCheckedThrowingContinuation bridge
func persistentPosts() async throws -> [Post] {
    typealias PostContinuation = CheckedContinuation<[Post], Error>
    return try await withCheckedThrowingContinuation { (continuation: PostContinuation) in
        self.getPersistentPosts { posts, error in
            if let error = error {
                continuation.resume(throwing: error)
            } else {
                continuation.resume(returning: posts)
            }
        }
    }
}
```

### Swift Package using Swift 6 mode with one Swift 5 target

```swift
// From src-9 §Swift 6 mode with Swift packages
// swift-tools-version: 6.0

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        .target(name: "FullyMigrated"),
        .target(
            name: "NotQuiteReadyYet",
            swiftSettings: [
                .swiftLanguageMode(.v5)
            ]
        )
    ]
)
```

### Setting default isolation per target via SwiftSetting

```swift
// From src-48 §Controlling the default
let package = Package(
    name: "Test",
    products: [
        .library(name: "Test", targets: ["Test"]),
    ],
    targets: [
        .target(
            name: "Test",
            swiftSettings: [
                .defaultIsolation(MainActor.self)
            ]
        ),
    ]
)
```

### Enabling approachable-concurrency upcoming features in a Swift package

```swift
// From src-39 §Enabling Approachable Concurrency for packages
// swift-tools-version: 6.2

.target(
    name: "YourPackageTarget",
    swiftSettings: [
        .enableUpcomingFeature("DisableOutwardActorInference"),
        .enableUpcomingFeature("GlobalActorIsolatedTypesUsability"),
        .enableUpcomingFeature("InferIsolatedConformances"),
        .enableUpcomingFeature("InferSendableFromCaptures"),
        .enableUpcomingFeature("NonisolatedNonsendingByDefault")
    ]
)
```

### nonisolated(nonsending) and @concurrent

```swift
// From src-14 §Proposed solution — nonisolated(nonsending)
class NotSendable {
  nonisolated(nonsending)
  func performAsync() async { ... }
}

actor MyActor {
  let x: NotSendable

  func call() async {
    await x.performAsync() // okay
  }
}
```

```swift
// From src-14 §Proposed solution — @concurrent
class NotSendable {
  @concurrent
  func alwaysSwitch() async { ... }
}

actor MyActor {
  let x: NotSendable

  func call() async {
    await x.alwaysSwitch() // error
  }
}
```

### Default isolation MainActor with nested behaviors

```swift
// From src-15 §Default actor isolation inference
// Built with -default-isolation MainActor

// @MainActor
func f() {}

// @MainActor
class C {
  // @MainActor
  init() { ... }

  // @MainActor
  deinit { ... }

  // @MainActor
  struct Nested { ... }

  // @MainActor
  static var value = 10
}

@globalActor
actor MyActor {
  // nonisolated
  init() { ... }
}
```

### Common compiler-error fix: global var

```swift
// From src-56 §Sendable Types — fix: isolate to a global actor
@MainActor
var supportedStyleCount = 42
```

```swift
// From src-56 §Sendable Types — fix: nonisolated(unsafe) with external synchronization
/// This value is only ever accessed while holding `styleLock`.
nonisolated(unsafe) var supportedStyleCount = 42
```

### Non-isolated deinit fix

```swift
// From src-56 §Non-Isolated Deinitialization — fix: unstructured Task capturing isolated value (not self)
actor BackgroundStyler {
    private let store = StyleStore()

    deinit {
        Task { [store] in
            await store.stopNotifications()
        }
    }
}
```

### @preconcurrency import

```swift
// From src-42 §What is the @preconcurrency attribute?
@preconcurrency import Auth0
```

### Isolated conformance (SE-0470)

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

### MainActor.assumeIsolated for legacy delegate APIs

```swift
// From src-24 §39:35
// Older delegate API on @MainActor with assumeIsolated
@MainActor
class CoffeeLocationDelegate: NSObject, CLLocationManagerDelegate {
    init() {
        let manager = CLLocationManager()
        manager.delegate = self
    }

    nonisolated func locationManager(_ manager: CLLocationManager,
                                     didUpdateLocations locations: [CLLocation]) {
        MainActor.assumeIsolated {
            // main-actor work
        }
    }
}
```

### Approachable concurrency code-along: nonisolated struct + @concurrent

```swift
// From src-26 §13:42 — decoupling PhotoProcessor from MainActor
nonisolated struct PhotoProcessor {
    let colorExtractor = ColorExtractor()

    @concurrent
    func process(data: Data) async -> ProcessedPhoto {
        let sticker = extractSticker(data)
        let colors = extractColors(data)
        return ProcessedPhoto(sticker: sticker, colors: colors)
    }
}
```

## Disagreements between sources

- **Whether to enable default `MainActor` isolation today.** Apple's WWDC 2025 talk recommends "enable Approachable Concurrency for all projects; for UI-interacting modules also set default actor isolation to 'main actor'" (SRC: src-25 §26:48), and Donny Wals advocates "when in doubt, isolating to the Main Actor is a good default; switch specific code to `@concurrent` when it needs to run on a background thread" (SRC: src-37 §So, should you set your default isolation to the Main Actor?). Matt Massicotte states: "Right now, though, I see myself sticking with a `nonisolated` default. I need more experience trying this out with real systems before I make up my mind." (SRC: src-48 §Choosing a default). Both views are preserved.

- **Whether migrating to Swift 6 today is the right goal for app teams.** Apple presents Swift 6 migration as a recommended workflow for any project with concurrent code (SRC: src-24 §07:35) (SRC: src-38 §Incrementally migrating your Xcode Projects and packages to Swift 6). Donny Wals concludes: "sticking with the Swift 5 language mode and going for strict concurrency is probably your safest bet" (SRC: src-36 §In Summary), and "I'm not even sure that migrating to Swift 6 should be one of your primary goals at this point in time" (SRC: src-36 §In Summary). Both views are preserved.

- **Whether `@unchecked Sendable` and `@preconcurrency` opt-outs are useful starting points.** Some sources warn that `@unchecked Sendable` undermines Swift's data race safety guarantees (SRC: src-21 §08:12) and that smuggling mutable state through it should be avoided (SRC: src-21 §08:12). Massicotte argues: "If you just put `@unchecked Sendable` and `@preconcurrency` all over your code base, did you really achieve something useful? I think the answer is very clear: absolutely." — describing them as a legitimate starting point that "really can help minimize disruption while also introducing some stronger safety guarantees" (SRC: src-45 §Unsafe opt-outs defeat the purpose). Both views are preserved.

- **Spelling of the `@concurrent` attribute in the vision document vs. the proposal.** The vision document SE introduction uses `@execution(concurrent)` (SRC: src-13 §Easing the introduction of basic async code), while SE-0461 ships the same feature as `@concurrent` and `nonisolated(nonsending)` (SRC: src-14 §Header) (SRC: src-13 §Easing the introduction of basic async code). The shipping spelling is in SE-0461.

## Open questions and gaps

Per the workspace `gaps.md`, no gaps were identified: every implied subtopic from `topic.md` is covered by at least one notes file with `status: complete`. Two source notes are intentionally not cited in this synthesis because they have `status: needs-paste` (the user can paste the transcripts later): src-29 and src-30 (YouTube transcripts). The covered-subtopic map in `gaps.md` cross-references the implied subtopics to representative notes files.
